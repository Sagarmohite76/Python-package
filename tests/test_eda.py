import os
import tempfile
import pandas as pd
import pytest
import sagaranalysis as sa
from sagaranalysis.eda import DatasetAnalyzer, InsightsGenerator

@pytest.fixture
def clean_sample_df():
    # Pre-cleaned structured dataset
    data = {
        "age": [25, 30, 35, 40, 45, 50, 55, 60, 65, 70],
        "salary": [50000, 60000, 65000, 70000, 80000, 90000, 110000, 130000, 150000, 200000],
        "department": ["HR", "HR", "IT", "IT", "IT", "Sales", "Sales", "Sales", "Exec", "Exec"],
        "target_churn": [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]
    }
    return pd.DataFrame(data)


def test_dataset_analyzer(clean_sample_df):
    analyzer = DatasetAnalyzer(clean_sample_df, target="target_churn")
    results = analyzer.analyze()
    
    # Check overview
    assert results["overview"]["num_rows"] == 10
    assert results["overview"]["num_columns"] == 4
    assert results["overview"]["target_detected"] == "target_churn"
    
    # Check column stats
    cols = results["columns"]
    assert "age" in cols
    assert cols["age"]["type"] == "numeric"
    assert cols["age"]["mean"] == 47.5
    assert cols["age"]["median"] == 47.5
    
    assert "department" in cols
    assert cols["department"]["type"] == "categorical"
    assert cols["department"]["top_value"] in ["IT", "Sales"]
    assert cols["department"]["unique_count"] == 4
    
    # Check correlations
    corr = results["correlation"]
    assert "age" in corr["columns"]
    assert "salary" in corr["columns"]
    assert len(corr["matrix"]) == 3  # 3 numeric columns (age, salary, target_churn)
    
    # Check target
    target_data = results["target"]
    assert target_data is not None
    assert target_data["type"] == "categorical"  # churn has values 0 and 1, treated as categorical
    assert "age" in target_data["relationships"]
    assert "grouped_means" in target_data["relationships"]["age"]


def test_insights_generator(clean_sample_df):
    analyzer = DatasetAnalyzer(clean_sample_df, target="target_churn")
    results = analyzer.analyze()
    
    generator = InsightsGenerator(results)
    insights = generator.generate()
    
    assert "general" in insights
    # Check for no duplicates success message
    assert any("no duplicate rows" in item["message"].lower() for item in insights["general"])


def test_report_object(clean_sample_df):
    # Run analysis
    report = sa.analysis(clean_sample_df, target="target_churn")
    
    # Verify report methods
    # 1. summary()
    summary_df = report.summary()
    assert isinstance(summary_df, pd.DataFrame)
    assert len(summary_df) == 4
    assert "Column" in summary_df.columns
    assert "Type" in summary_df.columns
    
    # 2. insights()
    insights_dict = report.insights()
    assert isinstance(insights_dict, dict)
    assert "general" in insights_dict
    
    # 3. save()
    with tempfile.TemporaryDirectory() as tmp_dir:
        report_path = os.path.join(tmp_dir, "test_report.html")
        report.save(report_path)
        assert os.path.exists(report_path)
        with open(report_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "SagarAnalysis" in content
            assert "target_churn" in content
            assert "Dataset Overview" in content
