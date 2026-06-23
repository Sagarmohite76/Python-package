import time
import logging
from typing import List, Tuple
import pandas as pd
from sagaranalysis.cleaning.base import CleaningStep

logger = logging.getLogger("sagaranalysis.cleaning")

class CleaningSummary:
    """
    Holds metadata and logs about a finished data cleaning session.
    """
    def __init__(self, initial_shape: Tuple[int, int]):
        self.initial_shape = initial_shape
        self.final_shape = initial_shape
        self.logs: List[str] = []
        self.execution_time_seconds: float = 0.0

    @property
    def rows_removed(self) -> int:
        return self.initial_shape[0] - self.final_shape[0]

    @property
    def cols_removed(self) -> int:
        return self.initial_shape[1] - self.final_shape[1]

    def add_logs(self, step_logs: List[str]) -> None:
        self.logs.extend(step_logs)

    def report(self) -> str:
        """
        Generates a clean markdown string detailing the cleaning summary.
        """
        report_lines = [
            "# Data Cleaning Summary Report",
            f"- **Execution Time:** {self.execution_time_seconds:.4f} seconds",
            f"- **Initial Shape:** {self.initial_shape[0]} rows, {self.initial_shape[1]} columns",
            f"- **Final Shape:** {self.final_shape[0]} rows, {self.final_shape[1]} columns",
            f"- **Rows Removed:** {self.rows_removed}",
            f"- **Columns Removed:** {self.cols_removed}",
            "\n## Operations Applied:"
        ]
        
        if self.logs:
            for log in self.logs:
                report_lines.append(f"- {log}")
        else:
            report_lines.append("- No operations performed.")
            
        return "\n".join(report_lines)

    def __str__(self) -> str:
        return self.report()

    def __repr__(self) -> str:
        return f"<CleaningSummary initial={self.initial_shape} final={self.final_shape} logs={len(self.logs)}>"


class CleaningPipeline:
    """
    Orchestrates the execution of multiple CleaningSteps.
    """
    def __init__(self):
        self.steps: List[CleaningStep] = []

    def add_step(self, step: CleaningStep) -> None:
        """
        Appends a cleaning step to the pipeline.
        """
        self.steps.append(step)

    def run(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, CleaningSummary]:
        """
        Runs all cleaning steps in the pipeline sequentially.
        """
        from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
        from halo import Halo
        
        start_time = time.time()
        summary = CleaningSummary(df.shape)
        
        cleaned_df = df.copy()
        
        # Display rich progress bar
        with Progress(
            SpinnerColumn(spinner_name="dots", style="cyan"),
            TextColumn("[cyan]{task.description}"),
            BarColumn(bar_width=30, style="dim cyan", complete_style="cyan"),
            TextColumn("[cyan]{task.percentage:>3.0f}%"),
            transient=True
        ) as progress:
            task = progress.add_task("Executing cleaning pipeline...", total=len(self.steps))
            for i, step in enumerate(self.steps):
                step_name = step.__class__.__name__
                progress.update(task, description=f"Step {i+1}/{len(self.steps)}: {step_name}")
                try:
                    cleaned_df, step_logs = step.execute(cleaned_df)
                    summary.add_logs(step_logs)
                except Exception as e:
                    logger.error(f"Error in cleaning step {step_name}: {e}", exc_info=True)
                    summary.add_logs([f"ERROR in {step_name}: {str(e)}"])
                
                # Introduce a small artificial delay so that progress updates are readable to users
                time.sleep(0.05)
                progress.advance(task, 1)

        # Show final success spinner
        success_spinner = Halo(text="Dataset cleaned successfully!", spinner="dots", color="cyan")
        success_spinner.start()
        success_spinner.succeed()

        summary.final_shape = cleaned_df.shape
        summary.execution_time_seconds = time.time() - start_time
        
        # Attach summary to the DataFrame attributes metadata
        cleaned_df.attrs["cleaning_summary"] = summary
        
        return cleaned_df, summary
