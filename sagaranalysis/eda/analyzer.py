from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from scipy.stats import skew

class DatasetAnalyzer:
    """
    Analyzes a pandas DataFrame to extract statistical summaries, missingness,
    data types, and target variable relationships.
    """
    def __init__(self, df: pd.DataFrame, target: Optional[str] = None):
        self.df = df.copy()
        self.target = target if target in df.columns else self._detect_target()
        
    def _detect_target(self) -> Optional[str]:
        """
        Attempts to automatically detect a target variable column based on common naming patterns.
        """
        common_names = ["target", "label", "class", "price", "y", "status", "outcome"]
        for name in common_names:
            for col in self.df.columns:
                if str(col).lower().strip() == name:
                    return col
        return None

    def analyze(self) -> Dict[str, Any]:
        """
        Executes analysis and returns a dictionary with all calculated metrics.
        """
        return {
            "overview": self._get_overview(),
            "columns": self._get_column_stats(),
            "correlation": self._get_correlation_matrix(),
            "target": self._get_target_analysis()
        }

    def _get_overview(self) -> Dict[str, Any]:
        """
        Extracts high-level dataset metrics.
        """
        total_cells = self.df.size
        missing_cells = self.df.isnull().sum().sum()
        missing_pct = (missing_cells / total_cells * 100) if total_cells > 0 else 0
        
        num_cols = len(self.df.columns)
        num_rows = len(self.df)
        
        # Count data types
        dtypes_counts = self.df.dtypes.value_counts()
        dtypes_dict = {str(k): int(v) for k, v in dtypes_counts.items()}

        return {
            "num_rows": num_rows,
            "num_columns": num_cols,
            "duplicate_rows": int(self.df.duplicated().sum()),
            "missing_cells": int(missing_cells),
            "missing_percentage": float(missing_pct),
            "memory_usage_bytes": int(self.df.memory_usage(deep=True).sum()),
            "dtypes": dtypes_dict,
            "target_detected": self.target
        }

    def _get_column_stats(self) -> Dict[str, Dict[str, Any]]:
        """
        Extracts metrics for each column based on its underlying type.
        """
        stats = {}
        for col in self.df.columns:
            series = self.df[col]
            missing_count = int(series.isnull().sum())
            missing_pct = float(missing_count / len(series) * 100) if len(series) > 0 else 0
            unique_count = int(series.nunique(dropna=True))
            unique_pct = float(unique_count / len(series) * 100) if len(series) > 0 else 0
            
            col_info = {
                "name": col,
                "missing_count": missing_count,
                "missing_percentage": missing_pct,
                "unique_count": unique_count,
                "unique_percentage": unique_pct,
            }

            # 1. Datetime column statistics
            if pd.api.types.is_datetime64_any_dtype(series):
                col_info["type"] = "datetime"
                col_info["min"] = str(series.min()) if series.notnull().any() else None
                col_info["max"] = str(series.max()) if series.notnull().any() else None
                col_info["range"] = str(series.max() - series.min()) if series.notnull().any() else None

            # 2. Numerical column statistics
            elif pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series) and unique_count > 2:
                col_info["type"] = "numeric"
                non_null = series.dropna()
                
                col_info["mean"] = float(non_null.mean()) if len(non_null) > 0 else 0.0
                col_info["std"] = float(non_null.std()) if len(non_null) > 1 else 0.0
                col_info["min"] = float(non_null.min()) if len(non_null) > 0 else 0.0
                col_info["q25"] = float(non_null.quantile(0.25)) if len(non_null) > 0 else 0.0
                col_info["median"] = float(non_null.median()) if len(non_null) > 0 else 0.0
                col_info["q75"] = float(non_null.quantile(0.75)) if len(non_null) > 0 else 0.0
                col_info["max"] = float(non_null.max()) if len(non_null) > 0 else 0.0
                col_info["skewness"] = float(skew(non_null)) if len(non_null) > 2 else 0.0
                
                # Outlier detection (IQR)
                iqr = col_info["q75"] - col_info["q25"]
                if iqr > 0:
                    lower = col_info["q25"] - 1.5 * iqr
                    upper = col_info["q75"] + 1.5 * iqr
                    outliers = ((non_null < lower) | (non_null > upper)).sum()
                    col_info["outlier_count"] = int(outliers)
                    col_info["outlier_percentage"] = float(outliers / len(non_null) * 100)
                else:
                    col_info["outlier_count"] = 0
                    col_info["outlier_percentage"] = 0.0

            # 3. Boolean/Categorical/Object statistics
            else:
                col_info["type"] = "categorical"
                non_null = series.dropna().astype(str)
                if len(non_null) > 0:
                    vc = non_null.value_counts()
                    col_info["top_value"] = str(vc.index[0])
                    col_info["top_frequency"] = int(vc.iloc[0])
                    col_info["top_percentage"] = float(vc.iloc[0] / len(non_null) * 100)
                    
                    # Top 10 frequencies
                    top_n = vc.head(10)
                    col_info["frequencies"] = {str(k): int(v) for k, v in top_n.items()}
                else:
                    col_info["top_value"] = None
                    col_info["top_frequency"] = 0
                    col_info["top_percentage"] = 0.0
                    col_info["frequencies"] = {}

            stats[col] = col_info
        return stats

    def _get_correlation_matrix(self) -> Dict[str, Any]:
        """
        Computes the Pearson correlation matrix for numerical features.
        """
        num_cols = self.df.select_dtypes(include=[np.number]).columns
        if len(num_cols) < 2:
            return {"columns": [], "matrix": []}
            
        corr_df = self.df[num_cols].corr(method="pearson").fillna(0.0)
        return {
            "columns": list(corr_df.columns),
            "matrix": corr_df.values.tolist()
        }

    def _get_target_analysis(self) -> Optional[Dict[str, Any]]:
        """
        Profiles the relationship between the target variable and other features.
        """
        if not self.target:
            return None
            
        target_series = self.df[self.target]
        target_type = "numeric" if (pd.api.types.is_numeric_dtype(target_series) and not pd.api.types.is_bool_dtype(target_series) and target_series.nunique() > 10) else "categorical"
        
        target_info = {
            "name": self.target,
            "type": target_type,
            "relationships": {}
        }
        
        # If target is numeric, calculate correlation coefficients with other numeric features
        if target_type == "numeric":
            num_cols = self.df.select_dtypes(include=[np.number]).columns
            for col in num_cols:
                if col != self.target:
                    corr_val = self.df[col].corr(target_series, method="pearson")
                    if not pd.isna(corr_val):
                        target_info["relationships"][col] = {
                            "correlation": float(corr_val)
                        }
        
        # If target is categorical, check associations or value breakdown
        else:
            vc = target_series.value_counts(dropna=True)
            target_info["distribution"] = {str(k): int(v) for k, v in vc.items()}
            
            # Simple aggregation check against numeric features
            num_cols = self.df.select_dtypes(include=[np.number]).columns
            for col in num_cols:
                try:
                    grp = self.df.groupby(self.target)[col].mean()
                    target_info["relationships"][col] = {
                        "grouped_means": {str(k): float(v) for k, v in grp.items() if not pd.isna(v)}
                    }
                except Exception:
                    pass

        return target_info
