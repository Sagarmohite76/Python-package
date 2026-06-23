import pandas as pd
import pytest
from sagaranalysis.visualization.plots import (
    plot_missing_values,
    plot_numerical_distribution,
    plot_categorical_frequency,
    plot_correlation_heatmap,
    plot_target_relationship
)

@pytest.fixture
def viz_df():
    data = {
        "num1": [1.0, 2.0, 3.0, 4.0, 5.0, None],
        "num2": [10.0, 20.0, 15.0, 30.0, 25.0, 100.0],  # 100 is outlier
        "cat1": ["X", "Y", "X", "Y", "Z", "X"],
        "target": [0, 1, 0, 1, 0, 1]
    }
    return pd.DataFrame(data)


def test_plot_missing_values(viz_df):
    # Has missing value in num1
    img_str = plot_missing_values(viz_df)
    assert img_str is not None
    assert img_str.startswith("data:image/png;base64,")
    
    # No missing values dataframe should return None
    no_miss_df = viz_df.dropna()
    img_str_none = plot_missing_values(no_miss_df)
    assert img_str_none is None


def test_plot_numerical_distribution(viz_df):
    img_str = plot_numerical_distribution(viz_df["num2"], "num2")
    assert img_str.startswith("data:image/png;base64,")


def test_plot_categorical_frequency(viz_df):
    img_str = plot_categorical_frequency(viz_df["cat1"], "cat1")
    assert img_str.startswith("data:image/png;base64,")


def test_plot_correlation_heatmap(viz_df):
    img_str = plot_correlation_heatmap(viz_df)
    assert img_str is not None
    assert img_str.startswith("data:image/png;base64,")


def test_plot_target_relationship(viz_df):
    # Numeric target, numeric feature
    img_str = plot_target_relationship(viz_df, "num1", "num2", "numeric")
    assert img_str.startswith("data:image/png;base64,")
    
    # Categorical target, numeric feature
    img_str_cat = plot_target_relationship(viz_df, "num1", "target", "categorical")
    assert img_str_cat.startswith("data:image/png;base64,")
    
    # Categorical target, categorical feature
    img_str_both_cat = plot_target_relationship(viz_df, "cat1", "target", "categorical")
    assert img_str_both_cat.startswith("data:image/png;base64,")
