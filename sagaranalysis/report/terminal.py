import sys
import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich import box
from pyfiglet import Figlet
from rich_gradient import Gradient

def run_boot_sequence():
    """
    Renders an animated retro boot sequence inside the terminal.
    """
    console = Console()
    print()
    
    # 1. FIGLET Title (Explicitly stacked using newline to prevent terminal wrap scramble)
    f = Figlet(font="slant")
    title_text = f.renderText("SAGAR\nANALYSIS")
    grad_title = Gradient(title_text, colors=["#4F46E5", "#0D9488"])
    
    from rich.align import Align
    console.print(Align.center(grad_title))
    
    # 2. Cyber Box Header (Centered and set to expand=False to fit text width exactly)
    header_text = Text("\nSAGAR ANALYSIS TERMINAL\nSECURITY CLEARANCE: L5\n", justify="center", style="cyan bold")
    header_panel = Panel(
        header_text,
        box=box.DOUBLE,
        border_style="cyan",
        expand=False
    )
    console.print(Align.center(header_panel))
    print()
    
    # 3. Boot sequence logs
    logs = [
        "> Boot Sequence Initiated...",
        "> Establishing connection to Data Core Hub...",
        "> Initializing telemetry sub-systems...",
        "> Fetching clearance credentials (L5)... Granted.",
        "> Profiling dataset distribution profiles..."
    ]
    for log in logs:
        console.print(f"[cyan]{log}[/cyan]")
        time.sleep(0.08)
        
    print()
    
    # 4. Animated loading progress bar
    bar_length = 40
    for i in range(bar_length + 1):
        percent = int((i / bar_length) * 100)
        filled = "█" * i
        empty = " " * (bar_length - i)
        sys.stdout.write(f"\r\033[36m[{filled}{empty}] {percent}%\033[0m")
        sys.stdout.flush()
        time.sleep(0.01)
        
    print("\n\n")


def render_terminal_report(analysis_results, plots, cleaning_summary=None):
    """
    Renders a stunning terminal-based report dashboard using rich CLI components.
    """
    console = Console()
    
    # 1. Run the interactive cyberpunk boot sequence
    run_boot_sequence()
    
    # 2. Overview Panel
    overview = analysis_results["overview"]
    overview_text = Text()
    overview_text.append("  [+] Row Count    : ", style="bold cyan")
    overview_text.append(f"{overview['num_rows']}\n", style="cyan")
    overview_text.append("  [+] Column Count : ", style="bold cyan")
    overview_text.append(f"{overview['num_columns']}\n", style="cyan")
    overview_text.append("  [!] Null Cells   : ", style="bold yellow")
    overview_text.append(f"{overview['missing_cells']} ({overview['missing_percentage']:.2f}%)\n", style="yellow")
    overview_text.append("  [!] Duplicates   : ", style="bold red")
    overview_text.append(f"{overview['duplicate_rows']}\n", style="red")
    overview_text.append("  [#] Memory Load  : ", style="bold green")
    overview_text.append(f"{overview['memory_usage_bytes'] / 1024:.2f} KB", style="green")
    
    overview_panel = Panel(
        overview_text,
        title="[bold magenta]SYSTEM OVERVIEW[/bold magenta]",
        title_align="left",
        box=box.DOUBLE,
        border_style="magenta",
        expand=False
    )
    console.print(overview_panel)
    print()
    
    # 3. Variable Stats Panel
    columns_data = analysis_results["columns"]
    table = Table(box=box.SIMPLE, show_header=True, header_style="bold cyan", expand=True)
    table.add_column("Variable", style="bold white")
    table.add_column("Type", style="bold")
    table.add_column("Missingness", style="dim")
    table.add_column("Telemetry Metrics", style="green")
    
    for col_name, col in columns_data.items():
        ctype = col["type"].upper()
        if ctype == "NUMERIC":
            type_badge = "[bold blue][ NUMERIC ][/bold blue]"
            stats_str = f"Mean: {col['mean']:.2f} | Median: {col['median']:.2f} | Std: {col['std']:.2f} | Outliers: {col['outlier_count']}"
        elif ctype == "CATEGORICAL":
            type_badge = "[bold green][ CATEGORICAL ][/bold green]"
            stats_str = f"Top: '{col['top_value']}' (Freq: {col['top_frequency']}, {col['top_percentage']:.1f}%)"
        else: # DATETIME
            type_badge = "[bold yellow][ DATETIME ][/bold yellow]"
            stats_str = f"Min: {col['min']} | Max: {col['max']}"
            
        missing_str = f"Nulls: {col['missing_count']} ({col['missing_percentage']:.1f}%)"
        table.add_row(col_name, type_badge, missing_str, stats_str)
        
    cols_panel = Panel(
        table,
        title="[bold blue]VARIABLE DATABASE TELEMETRY[/bold blue]",
        title_align="left",
        box=box.DOUBLE,
        border_style="blue"
    )
    console.print(cols_panel)
    print()
    
    # 4. Insights Panel
    from sagaranalysis.eda.insights import InsightsGenerator
    generator = InsightsGenerator(analysis_results)
    insights = generator.generate()
    
    insights_text = Text()
    first = True
    for category, items in insights.items():
        if not items:
            continue
        if not first:
            insights_text.append("\n")
        first = False
        insights_text.append(f"// {category.upper()}\n", style="bold yellow")
        for item in items:
            level = item["level"]
            msg = item["message"]
            if level == "warning":
                insights_text.append("  [ WARN ] ", style="bold yellow")
                insights_text.append(f"{msg}\n", style="yellow")
            elif level == "success":
                insights_text.append("  [  OK  ] ", style="bold green")
                insights_text.append(f"{msg}\n", style="green")
            else: # info
                insights_text.append("  [ INFO ] ", style="bold cyan")
                insights_text.append(f"{msg}\n", style="cyan")
            
    if insights:
        insights_text.rstrip()
        insights_panel = Panel(
            insights_text,
            title="[bold yellow]ANOMALY DETECTION & INSIGHTS[/bold yellow]",
            title_align="left",
            box=box.DOUBLE,
            border_style="yellow"
        )
        console.print(insights_panel)
        print()
        
    # 5. Cleaning Log Panel
    if cleaning_summary:
        log_text = Text()
        log_text.append("  Initial Shape : ", style="bold cyan")
        log_text.append(f"{cleaning_summary.initial_shape[0]} rows, {cleaning_summary.initial_shape[1]} columns\n")
        log_text.append("  Final Shape   : ", style="bold cyan")
        log_text.append(f"{cleaning_summary.final_shape[0]} rows, {cleaning_summary.final_shape[1]} columns\n")
        log_text.append("  Rows Removed  : ", style="bold red")
        log_text.append(f"{cleaning_summary.rows_removed}\n")
        log_text.append("  Cols Removed  : ", style="bold red")
        log_text.append(f"{cleaning_summary.cols_removed}\n\n")
        
        log_text.append("  Executed Operations:\n", style="bold yellow")
        for log in cleaning_summary.logs:
            if "Renamed" in log or "more columns renamed" in log:
                log_text.append(f"      » {log}\n", style="dim")
            elif "Standardized" in log:
                log_text.append("    [  OK  ] ", style="bold green")
                log_text.append(f"{log}\n", style="cyan")
            elif "Removed" in log:
                log_text.append("    [  OK  ] ", style="bold green")
                log_text.append(f"{log}\n", style="cyan")
            elif "Dropped" in log:
                log_text.append("    [ DROP ] ", style="bold red")
                log_text.append(f"{log}\n", style="cyan")
            elif "Coerced" in log:
                log_text.append("    [COERCE] ", style="bold yellow")
                log_text.append(f"{log}\n", style="cyan")
            elif "Trimmed" in log:
                log_text.append("    [ TRIM ] ", style="bold yellow")
                log_text.append(f"{log}\n", style="cyan")
            elif "Imputed" in log or "filled with" in log or "filled using" in log:
                log_text.append("    [IMPUTE] ", style="bold magenta")
                log_text.append(f"{log}\n", style="cyan")
            elif "Handled" in log or "clipped" in log:
                log_text.append("    [OUTLIR] ", style="bold red")
                log_text.append(f"{log}\n", style="cyan")
            else:
                log_text.append("    [  OK  ] ", style="bold green")
                log_text.append(f"{log}\n", style="cyan")
                
        log_text.rstrip()
        cleaning_panel = Panel(
            log_text,
            title="[bold green]DATA CLEANING PIPELINE METRICS[/bold green]",
            title_align="left",
            box=box.DOUBLE,
            border_style="green"
        )
        console.print(cleaning_panel)
