import numpy as np
import pandas as pd
import pytest
import sagaranalysis as sa
from sagaranalysis.cleaning.rules import (
    ColumnStandardizer,
    DuplicateRemover,
    ColumnDropper,
    TypeCoercer,
    MissingImputer,
    OutlierHandler
)

@pytest.fixture
def sample_dirty_df():
    data = {
        "First Name  ": ["Sagar", "Alice", "Sagar", "Bob", "Charlie"],  # extra spaces, duplicate Sagar row
        "Total (USD)": ["$1,200.50", " $950.00 ", "$1,200.50", "1,500.00", "invalid_num"], # currency signs, spaces, commas
        "Is_Active": ["Yes", "No", "Yes", "Yes", "No"], # binary values
        "Join Date": ["2026-01-01", "2026-02-15", "2026-01-01", "2026-03-20", "not-a-date"], # datetime strings
        "Constant_Col": [42, 42, 42, 42, 42], # constant column
        "Mostly_Null": [None, "Val", None, None, None], # >60% nulls
        "Outlier_Col": [10.0, 12.0, 10.0, 11.0, 500.0] # 500 is outlier
    }
    return pd.DataFrame(data)


def test_column_standardizer():
    df = pd.DataFrame({"CamelCaseCol": [1], "Space Col": [2], "Special!@#Col": [3]})
    cleaner = ColumnStandardizer()
    res_df, logs = cleaner.execute(df)
    
    assert "camel_case_col" in res_df.columns
    assert "space_col" in res_df.columns
    assert "special_col" in res_df.columns
    assert len(logs) > 0


def test_duplicate_remover():
    df = pd.DataFrame({"a": [1, 1, 2], "b": [3, 3, 4]})
    cleaner = DuplicateRemover()
    res_df, logs = cleaner.execute(df)
    
    assert len(res_df) == 2
    assert len(logs) > 0
    assert "Removed 1 duplicate rows" in logs[0]


def test_column_dropper():
    df = pd.DataFrame({
        "keep": [1, 2, 3, 4, 5],
        "const": [1, 1, 1, 1, 1],
        "nulls": [None, None, None, 4, 5]
    })
    cleaner = ColumnDropper(missing_threshold=0.5, constant_threshold=0.9)
    res_df, logs = cleaner.execute(df)
    
    assert "keep" in res_df.columns
    assert "const" not in res_df.columns
    assert "nulls" not in res_df.columns
    assert len(res_df.columns) == 1
    assert any("Dropped column 'const'" in log for log in logs)
    assert any("Dropped column 'nulls'" in log for log in logs)


def test_type_coercer():
    df = pd.DataFrame({
        "num": ["$1,000.50", "2,500", "  350.25%  ", None],
        "bool": ["Yes", "No", "Yes", "No"],
        "date": ["2026-01-01", "2026-05-12", "2026-08-30", None],
        "text": ["  hello  ", "  world  ", None, "ok"]
    })
    cleaner = TypeCoercer()
    res_df, logs = cleaner.execute(df)
    
    assert pd.api.types.is_numeric_dtype(res_df["num"])
    assert res_df["bool"].dtype == bool
    assert pd.api.types.is_datetime64_any_dtype(res_df["date"])
    assert res_df["text"].iloc[0] == "hello"  # trimmed


def test_missing_imputer():
    # Numeric normal (mean) vs numeric skewed (median)
    normal_numeric = [10.0, 11.0, 9.0, 10.0, 11.0, 9.0, 10.0, None]
    skewed_numeric = [1.0, 2.0, 1.5, 2.0, 1.0, 1.5, 100.0, None]  # 100 makes it skewed
    categorical = ["A", "A", "A", "B", "B", None, None, None]
    
    df = pd.DataFrame({
        "norm": normal_numeric,
        "skew": skewed_numeric,
        "cat": categorical
    })
    
    cleaner = MissingImputer()
    res_df, logs = cleaner.execute(df)
    
    assert res_df["norm"].isnull().sum() == 0
    assert res_df["skew"].isnull().sum() == 0
    assert res_df["cat"].isnull().sum() == 0
    
    # Normal numeric gets filled with mean of 10.0 -> 10.0
    assert res_df["norm"].iloc[-1] == 10.0
    # Skewed gets filled with median (1.5)
    assert res_df["skew"].iloc[-1] == 1.5


def test_outlier_handler():
    df = pd.DataFrame({"val": [10.0, 11.0, 12.0, 10.0, 11.0, 12.0, 500.0]})
    cleaner = OutlierHandler(multiplier=1.5)
    res_df, logs = cleaner.execute(df)
    
    # 500.0 should be clipped
    assert res_df["val"].max() < 20.0
    assert any("clipped 1 outliers" in log for log in logs)


def test_pipeline_integration(sample_dirty_df):
    cleaned_df = sa.clean(sample_dirty_df)
    
    # Check shape change
    assert cleaned_df.shape[0] == 4  # 1 duplicate row removed
    assert "constant_col" not in cleaned_df.columns  # constant dropped
    assert "mostly_null" not in cleaned_df.columns  # highly missing dropped
    
    # Check renaming
    assert "first_name" in cleaned_df.columns
    assert "total_u_s_d" in cleaned_df.columns
    
    # Check outliers clipped (500 should be clipped to around 318.875 due to small sample size IQR)
    assert cleaned_df["outlier_col"].max() < 350.0
    
    # Check cleaning summary attachment
    assert "cleaning_summary" in cleaned_df.attrs
    summary = cleaned_df.attrs["cleaning_summary"]
    assert isinstance(summary, sa.cleaning.CleaningSummary)
    assert summary.initial_shape == (5, 7)
    assert summary.final_shape == (4, 5)
    assert len(summary.logs) > 0
    
    report_text = summary.report()
    assert "**Initial Shape:** 5 rows, 7 columns" in report_text
    assert "**Final Shape:** 4 rows, 5 columns" in report_text
