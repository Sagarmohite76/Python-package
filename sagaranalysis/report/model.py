import os
import tempfile
import webbrowser
import logging
from typing import Dict, Any, List, Optional
import pandas as pd
from jinja2 import Template
from sagaranalysis.cleaning.pipeline import CleaningSummary
from sagaranalysis.report.templates import REPORT_TEMPLATE

logger = logging.getLogger("sagaranalysis.report")

class Report:
    """
    Encapsulates results from the statistical analysis and coordinates displaying 
    or exporting reports.
    """
    def __init__(
        self, 
        analysis_results: Dict[str, Any], 
        plots: Dict[str, str], 
        cleaning_summary: Optional[CleaningSummary] = None
    ):
        self.analysis_results = analysis_results
        self.plots = plots
        self.cleaning_summary = cleaning_summary

    def save(self, path: str) -> None:
        """
        Saves the analysis as a self-contained HTML report.

        Args:
            path: Target file path (e.g. 'report.html').
        """
        logger.info(f"Generating HTML report and saving to: {path}")
        
        # Parse template
        template = Template(REPORT_TEMPLATE)
        
        # Calculate clean lists for Jinja rendering
        overview = self.analysis_results["overview"]
        columns = self.analysis_results["columns"]
        correlation = self.analysis_results["correlation"]
        target = self.analysis_results["target"]
        
        # Extract raw insights list
        from sagaranalysis.eda.insights import InsightsGenerator
        generator = InsightsGenerator(self.analysis_results)
        raw_insights = generator.generate()

        html_content = template.render(
            overview=overview,
            columns=columns,
            correlation=correlation,
            target=target,
            plots=self.plots,
            insights=raw_insights,
            cleaning_summary=self.cleaning_summary
        )

        with open(path, "w", encoding="utf-8") as f:
            f.write(html_content)
        logger.info("Report saved successfully.")

    def show_browser(self) -> None:
        """
        Saves the HTML report to a temporary file and automatically opens it in the default web browser.
        """
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as temp_file:
            temp_path = temp_file.name
        
        self.save(temp_path)
        webbrowser.open(f"file://{os.path.abspath(temp_path)}")
        logger.info(f"Report opened automatically in default web browser from: {temp_path}")

    def show(self, terminal: bool = False) -> None:
        """
        Display the profiling report.
        
        By default (terminal=False), saves the HTML report to a temporary file and 
        opens it in the default web browser without cluttering the local workspace.
        
        If terminal=True, renders the dashboard directly inside the terminal using rich formatting.
        """
        if terminal:
            from sagaranalysis.report.terminal import render_terminal_report
            render_terminal_report(
                self.analysis_results, 
                self.plots, 
                cleaning_summary=self.cleaning_summary
            )
        else:
            self.show_browser()

    def insights(self) -> Dict[str, List[str]]:
        """
        Returns a dictionary of raw text insights sorted by category.
        """
        from sagaranalysis.eda.insights import InsightsGenerator
        generator = InsightsGenerator(self.analysis_results)
        grouped = generator.generate()
        
        # Flatten dictionary to list of plain message strings
        return {
            category: [item["message"] for item in items]
            for category, items in grouped.items()
        }

    def summary(self) -> pd.DataFrame:
        """
        Returns a summary pandas DataFrame describing the profiling metrics of all columns.
        """
        data = []
        for col_name, col in self.analysis_results["columns"].items():
            row_data = {
                "Column": col_name,
                "Type": col["type"],
                "Missing Count": col["missing_count"],
                "Missing %": col["missing_percentage"],
                "Unique Count": col["unique_count"],
                "Unique %": col["unique_percentage"]
            }
            if col["type"] == "numeric":
                row_data["Mean"] = col.get("mean")
                row_data["Median"] = col.get("median")
                row_data["Std Dev"] = col.get("std")
            else:
                row_data["Mean"] = None
                row_data["Median"] = None
                row_data["Std Dev"] = None
            data.append(row_data)
            
        return pd.DataFrame(data)
