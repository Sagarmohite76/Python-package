import sys
import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich import box
from rich.align import Align
from pyfiglet import Figlet
from rich_gradient import Gradient

def run_boot_sequence():
    console = Console()
    print()
    
    # 1. FIGLET Title (Stacked explicitly using \n)
    f = Figlet(font="slant")
    title_text = f.renderText("SAGAR\nANALYSIS")
    grad_title = Gradient(title_text, colors=["#4F46E5", "#0D9488"])
    
    # Center the stacked title banner
    console.print(Align.center(grad_title))
    
    # 2. Cyber Box Header (Centered and non-expanding)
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
    
    # 4. Animated progress bar
    bar_length = 40
    for i in range(bar_length + 1):
        percent = int((i / bar_length) * 100)
        filled = "█" * i
        empty = " " * (bar_length - i)
        sys.stdout.write(f"\r\033[36m[{filled}{empty}] {percent}%\033[0m")
        sys.stdout.flush()
        time.sleep(0.01)
        
    print("\n\n")

def main():
    run_boot_sequence()
    
    overview = {
        "num_rows": 200,
        "num_columns": 7,
        "missing_cells": 0,
        "missing_percentage": 0.0,
        "duplicate_rows": 0,
        "memory_usage_bytes": 23920
    }
    
    console = Console()
    
    # Overview Panel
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

if __name__ == "__main__":
    main()
