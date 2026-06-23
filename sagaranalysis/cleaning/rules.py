import re
from typing import Tuple, List, Optional
import numpy as np
import pandas as pd
from scipy.stats import skew
from sagaranalysis.cleaning.base import CleaningStep

class ColumnStandardizer(CleaningStep):
    """
    Standardizes column names to snake_case, removing special characters and collapsing underscores.
    """
    def execute(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        df = df.copy()
        old_cols = list(df.columns)
        new_cols = []
        logs = []

        for col in old_cols:
            col_str = str(col).strip()
            # Convert CamelCase to snake_case
            col_str = re.sub(r'(?<!^)(?=[A-Z])', '_', col_str)
            # Replace spaces and common delimiters with underscores
            col_str = re.sub(r'[\s\-/\.\\\:]+', '_', col_str)
            # Remove all other non-alphanumeric (and non-underscore) characters
            col_str = re.sub(r'[^\w]', '', col_str)
            # Convert to lowercase
            col_str = col_str.lower()
            # Collapse multiple underscores
            col_str = re.sub(r'_+', '_', col_str)
            # Strip leading/trailing underscores
            col_str = col_str.strip('_')
            
            if not col_str:
                col_str = f"unnamed_column_{len(new_cols)}"
            new_cols.append(col_str)

        # Handle duplicates in new column names by appending suffix
        final_cols = []
        seen = {}
        for col in new_cols:
            if col in seen:
                seen[col] += 1
                final_cols.append(f"{col}_{seen[col]}")
            else:
                seen[col] = 0
                final_cols.append(col)

        df.columns = final_cols
        
        changed = [f"Renamed '{o}' -> '{n}'" for o, n in zip(old_cols, final_cols) if o != n]
        if changed:
            logs.append(f"Standardized {len(changed)} column names to snake_case.")
            logs.extend(changed[:5])  # log first 5 renames
            if len(changed) > 5:
                logs.append(f"... and {len(changed) - 5} more columns renamed.")
        else:
            logs.append("All column names already matched standard format.")
            
        return df, logs


class DuplicateRemover(CleaningStep):
    """
    Detects and removes duplicate rows from the DataFrame.
    """
    def execute(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        df = df.copy()
        dup_count = df.duplicated().sum()
        logs = []
        if dup_count > 0:
            df = df.drop_duplicates().reset_index(drop=True)
            logs.append(f"Removed {dup_count} duplicate rows. Row count went from {len(df) + dup_count} to {len(df)}.")
        else:
            logs.append("No duplicate rows found.")
        return df, logs


class ColumnDropper(CleaningStep):
    """
    Drops columns that are constant or have highly missing values.
    """
    def __init__(self, missing_threshold: float = 0.60, constant_threshold: float = 0.99):
        self.missing_threshold = missing_threshold
        self.constant_threshold = constant_threshold

    def execute(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        df = df.copy()
        logs = []
        to_drop = []

        total_rows = len(df)
        if total_rows == 0:
            return df, ["DataFrame is empty; no columns dropped."]

        for col in df.columns:
            # Check highly missing
            missing_ratio = df[col].isnull().sum() / total_rows
            if missing_ratio > self.missing_threshold:
                to_drop.append((col, f"highly missing ({missing_ratio:.1%} missing)"))
                continue

            # Check constant (value counts of the most frequent value)
            non_null_val = df[col].dropna()
            if len(non_null_val) > 0:
                most_frequent_ratio = non_null_val.value_counts(normalize=True).iloc[0]
                if most_frequent_ratio >= self.constant_threshold:
                    to_drop.append((col, f"constant/near-constant ({most_frequent_ratio:.1%} identical values)"))
            else:
                to_drop.append((col, "empty column"))

        if to_drop:
            dropped_names = [item[0] for item in to_drop]
            df = df.drop(columns=dropped_names)
            for col, reason in to_drop:
                logs.append(f"Dropped column '{col}' because it was {reason}.")
        else:
            logs.append("No columns met the criteria for dropping (highly missing/constant).")

        return df, logs


class TypeCoercer(CleaningStep):
    """
    Guesses and corrects data types (string to numeric, string to datetime, binary to boolean).
    """
    def execute(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        df = df.copy()
        logs = []
        coerced_count = 0

        for col in df.columns:
            col_series = df[col]
            if pd.api.types.is_string_dtype(col_series) or pd.api.types.is_object_dtype(col_series) or isinstance(col_series.dtype, pd.CategoricalDtype):
                # Sample non-null values to analyze type
                non_null_vals = col_series.dropna().astype(str).str.strip()
                if len(non_null_vals) == 0:
                    continue

                # 1. Check if dates
                # Try parsing with pd.to_datetime
                try:
                    # Filter out purely numeric strings to avoid converting zipcodes/IDs to dates
                    if not non_null_vals.str.match(r'^\d+$').all():
                        import warnings
                        with warnings.catch_warnings():
                            warnings.filterwarnings("ignore", category=UserWarning, message=".*Could not infer format.*")
                            converted_dates = pd.to_datetime(col_series, errors='coerce')
                        success_rate = converted_dates.notnull().sum() / len(non_null_vals)
                        if success_rate > 0.75:
                            df[col] = converted_dates
                            logs.append(f"Coerced column '{col}' to datetime (parsed {success_rate:.1%} successfully).")
                            coerced_count += 1
                            continue
                except Exception:
                    pass

                # 2. Check if numeric stored as string (e.g. "$1,200.50", "45%", "  -23.4 ")
                cleaned_numeric = non_null_vals.str.replace(r'[\$,%\s]', '', regex=True)
                # Handle comma separations: check if it looks like a number with comma separation
                cleaned_numeric = cleaned_numeric.str.replace(r',', '', regex=False)
                
                # Check if elements are parseable as floats
                try:
                    converted_numeric = pd.to_numeric(cleaned_numeric, errors='coerce')
                    numeric_success_rate = converted_numeric.notnull().sum() / len(non_null_vals)
                    if numeric_success_rate > 0.85:
                        # Apply to original series after clearing out noise
                        original_cleaned = col_series.astype(str).str.replace(r'[\$,%\s]', '', regex=True).str.replace(r',', '', regex=False)
                        df[col] = pd.to_numeric(original_cleaned, errors='coerce')
                        logs.append(f"Coerced string column '{col}' to numeric (converted {numeric_success_rate:.1%} successfully).")
                        coerced_count += 1
                        continue
                except Exception:
                    pass

                # 3. Check if binary/boolean values (e.g. Yes/No, Y/N, True/False, T/F)
                unique_vals = set(non_null_vals.str.lower().unique())
                boolean_mappings = {
                    ('yes', 'no'): {'yes': True, 'no': False},
                    ('y', 'n'): {'y': True, 'n': False},
                    ('true', 'false'): {'true': True, 'false': False},
                    ('t', 'f'): {'t': True, 'f': False},
                    ('1', '0'): {'1': True, '0': False}
                }
                for keys, mapping in boolean_mappings.items():
                    if unique_vals.issubset(set(keys)):
                        df[col] = col_series.astype(str).str.strip().str.lower().map(mapping).astype(bool)
                        logs.append(f"Coerced column '{col}' to boolean using mapping {keys}.")
                        coerced_count += 1
                        break

        # Trim whitespace from remaining object/string columns
        trimmed_cols = 0
        for col in df.columns:
            if pd.api.types.is_string_dtype(df[col]) or pd.api.types.is_object_dtype(df[col]):
                try:
                    df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
                    trimmed_cols += 1
                except Exception:
                    pass
        if trimmed_cols > 0:
            logs.append(f"Trimmed whitespace in {trimmed_cols} string/object columns.")

        if coerced_count == 0 and trimmed_cols == 0:
            logs.append("No columns required type coercion or trimming.")
            
        return df, logs


class MissingImputer(CleaningStep):
    """
    Intelligently imputes missing values based on statistics and data types.
    """
    def execute(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        df = df.copy()
        logs = []
        imputed_summary = []

        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count == 0:
                continue

            # Numerical Imputation
            if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
                # Calculate skewness to choose between mean and median
                col_skew = skew(df[col].dropna()) if len(df[col].dropna()) > 2 else 0
                if abs(col_skew) > 1.0:
                    fill_val = df[col].median()
                    method = f"median ({fill_val:.4f}, skewness={col_skew:.2f})"
                else:
                    fill_val = df[col].mean()
                    method = f"mean ({fill_val:.4f}, skewness={col_skew:.2f})"
                df[col] = df[col].fillna(fill_val)
                imputed_summary.append(f"'{col}': {null_count} values filled with {method}")

            # Datetime Imputation
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                # Use forward fill for time series or mode for static date stamps
                # Let's check if the column has duplicate dates or not. Forward fill is safer
                df[col] = df[col].ffill().bfill()
                imputed_summary.append(f"'{col}': {null_count} dates filled using forward/backward fill")

            # Categorical / Object Imputation
            else:
                total_vals = len(df)
                missing_ratio = null_count / total_vals
                if missing_ratio < 0.05:  # small missing ratio, fill with mode
                    mode_series = df[col].mode()
                    if not mode_series.empty:
                        fill_val = mode_series.iloc[0]
                        df[col] = df[col].fillna(fill_val)
                        imputed_summary.append(f"'{col}': {null_count} values filled with mode ('{fill_val}')")
                    else:
                        df[col] = df[col].fillna("Unknown")
                        imputed_summary.append(f"'{col}': {null_count} values filled with 'Unknown'")
                else:
                    df[col] = df[col].fillna("Unknown")
                    imputed_summary.append(f"'{col}': {null_count} values filled with 'Unknown' (missing ratio {missing_ratio:.1%} > 5%)")

        if imputed_summary:
            logs.append(f"Imputed missing values in {len(imputed_summary)} columns.")
            logs.extend(imputed_summary)
        else:
            logs.append("No missing values found to impute.")

        return df, logs


class OutlierHandler(CleaningStep):
    """
    Detects numerical outliers using Interquartile Range (IQR) and clips them to 1.5 * IQR bounds.
    """
    def __init__(self, multiplier: float = 1.5):
        self.multiplier = multiplier

    def execute(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        df = df.copy()
        logs = []
        outlier_summary = []

        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
                # Skip binary columns (0/1) or columns with very few unique values
                if df[col].nunique() <= 2:
                    continue

                q25 = df[col].quantile(0.25)
                q75 = df[col].quantile(0.75)
                iqr = q75 - q25

                if iqr == 0:
                    continue

                lower_bound = q25 - self.multiplier * iqr
                upper_bound = q75 + self.multiplier * iqr

                # Count how many outliers will be clipped
                lower_outliers = (df[col] < lower_bound).sum()
                upper_outliers = (df[col] > upper_bound).sum()
                total_outliers = lower_outliers + upper_outliers

                if total_outliers > 0:
                    df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
                    outlier_summary.append(
                        f"'{col}': clipped {total_outliers} outliers "
                        f"({lower_outliers} lower < {lower_bound:.2f}, "
                        f"{upper_outliers} upper > {upper_bound:.2f})"
                    )

        if outlier_summary:
            logs.append(f"Handled numerical outliers in {len(outlier_summary)} columns by clipping to {self.multiplier}*IQR.")
            logs.extend(outlier_summary)
        else:
            logs.append("No numerical outliers detected.")

        return df, logs
