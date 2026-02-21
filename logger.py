import logging
import sys
from rich.console import Console
from rich.logging import RichHandler
from rich.status import Status
from contextlib import contextmanager

# Global rich console
console = Console()

def get_logger(name: str):
    """Returns a logger configured with Rich support."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True, console=console, show_time=False)]
    )
    return logging.getLogger(name)

@contextmanager
def spinner(message: str):
    """Context manager for showing a spinner using Rich."""
    with console.status(f"[bold green]{message}...") as status:
        yield status

def success(message: str):
    console.print(f"[bold green]✔[/bold green] {message}")

def error(message: str):
    console.print(f"[bold red]✘[/bold red] {message}", style="bold red")

def info(message: str):
    console.print(f"[bold blue]ℹ[/bold blue] {message}")

def warning(message: str):
    console.print(f"[bold yellow]⚠[/bold yellow] {message}")
