import logging
from typing import Optional, Dict
import pandas as pd

# Setup package logging
logging.getLogger("sagaranalysis").addHandler(logging.NullHandler())

from sagaranalysis.cleaning import (
    CleaningPipeline,
    ColumnStandardizer,
    DuplicateRemover,
    ColumnDropper,
    TypeCoercer,
    MissingImputer,
    OutlierHandler,
    CleaningSummary
)
from sagaranalysis.eda import DatasetAnalyzer
from sagaranalysis.report import Report
from sagaranalysis.visualization import (
    plot_missing_values,
    plot_numerical_distribution,
    plot_categorical_frequency,
    plot_correlation_heatmap,
    plot_target_relationship
)

def clean(
    df: pd.DataFrame,
    missing_threshold: float = 0.60,
    constant_threshold: float = 0.99,
    outlier_multiplier: float = 1.5
) -> pd.DataFrame:
    """
    Cleans a pandas DataFrame in one line.
    
    Standardizes column names, removes duplicates, drops constant or highly missing 
    columns, coerces types (dates, numbers-as-strings, booleans), imputes missing values 
    intelligently, and clips outliers.
    
    Args:
        df: The pandas DataFrame to clean.
        missing_threshold: Percentage of null values above which a column is dropped (default 60%).
        constant_threshold: Percentage of duplicate values above which a column is dropped (default 99%).
        outlier_multiplier: IQR multiplier for clipping outliers (default 1.5).
        
    Returns:
        A cleaned copy of the DataFrame with `attrs['cleaning_summary']` set to a `CleaningSummary` object.
    """
    pipeline = CleaningPipeline()
    pipeline.add_step(ColumnStandardizer())
    pipeline.add_step(DuplicateRemover())
    pipeline.add_step(ColumnDropper(missing_threshold, constant_threshold))
    pipeline.add_step(TypeCoercer())
    pipeline.add_step(MissingImputer())
    pipeline.add_step(OutlierHandler(outlier_multiplier))
    
    cleaned_df, summary = pipeline.run(df)
    return cleaned_df


def analysis(df: pd.DataFrame, target: Optional[str] = None) -> Report:
    """
    Analyzes a pandas DataFrame in one line and returns an interactive Report object.
    
    Extracts descriptive statistics, profiles each column, generates base64-encoded 
    visualizations, and runs automated insight checks.
    
    Args:
        df: The pandas DataFrame to analyze.
        target: Optional target column name. If not specified, attempts to auto-detect.
        
    Returns:
        A Report object ready to show, save, summarize, or expose insights.
    """
    from halo import Halo
    spinner = Halo(text="Analyzing dataset features...", spinner="dots", color="magenta")
    spinner.start()
    
    try:
        # 1. Perform calculations
        analyzer = DatasetAnalyzer(df, target=target)
        results = analyzer.analyze()
        
        detected_target = results["overview"]["target_detected"]
        detected_target_type = results["target"]["type"] if results["target"] else None

        # 2. Generate Base64 Visualizations
        plots: Dict[str, str] = {}
        
        # Missing values plot (returns None if no missing values)
        missing_plot = plot_missing_values(df)
        if missing_plot:
            plots["missingness"] = missing_plot

        # Column distributions
        for col_name, col_meta in results["columns"].items():
            series = df[col_name]
            if col_meta["type"] == "numeric":
                plots[col_name] = plot_numerical_distribution(series, col_name)
            elif col_meta["type"] == "categorical":
                plots[col_name] = plot_categorical_frequency(series, col_name)

        # Correlation heatmap
        corr_heatmap = plot_correlation_heatmap(df)
        if corr_heatmap:
            plots["correlation"] = corr_heatmap

        # Target relationships
        if detected_target and results["target"]:
            relationships = results["target"].get("relationships", {})
            for feat in relationships.keys():
                plots[f"target_{feat}"] = plot_target_relationship(
                    df, feat, detected_target, detected_target_type
                )

        # 3. Retrieve any cleaning summary attached to the DataFrame
        cleaning_summary = df.attrs.get("cleaning_summary")
        
        spinner.succeed("Statistical profiling and visual analytics complete!")
        # 4. Construct Report
        return Report(results, plots, cleaning_summary=cleaning_summary)
    except Exception as e:
        spinner.fail(f"Analysis failed: {str(e)}")
        raise e
