"""Interactive checkbox-style selection menu using InquirerPy."""

from InquirerPy import inquirer
from InquirerPy.separator import Separator
from rich.console import Console
from rich.table import Table

console = Console()

TOOL_CHOICES = [
    Separator("── Web Servers ──"),
    {"name": "Nginx", "value": "nginx"},
    {"name": "Apache2", "value": "apache2"},
    Separator("── Databases ──"),
    {"name": "MySQL", "value": "mysql"},
    {"name": "MariaDB", "value": "mariadb"},
    {"name": "PostgreSQL", "value": "postgresql"},
    Separator("── Extras ──"),
    {"name": "Redis", "value": "redis"},
    {"name": "Docker", "value": "docker"},
    {"name": "Certbot (SSL)", "value": "certbot"},
]

# Maps a value key → human-readable label
LABELS = {
    "nginx": "Nginx",
    "apache2": "Apache2",
    "mysql": "MySQL",
    "mariadb": "MariaDB",
    "postgresql": "PostgreSQL",
    "redis": "Redis",
    "docker": "Docker",
    "certbot": "Certbot (SSL)",
}


def prompt_selection() -> list[str]:
    """Show the checkbox prompt and return a list of selected value keys."""
    selected = inquirer.checkbox(
        message="Select tools to install (Space to toggle, Enter to confirm):",
        choices=TOOL_CHOICES,
        instruction="(↑↓ move, Space select, Enter confirm)",
    ).execute()

    return selected


def show_summary(selected: list[str]) -> bool:
    """Print a summary table and ask for confirmation. Returns True to proceed."""
    if not selected:
        console.print("[yellow]No tools selected. Exiting.[/yellow]")
        return False

    table = Table(title="Installation Summary", show_lines=True)
    table.add_column("#", style="cyan", justify="right")
    table.add_column("Tool", style="green")

    for idx, key in enumerate(selected, 1):
        table.add_row(str(idx), LABELS.get(key, key))

    console.print()
    console.print(table)
    console.print()

    confirm = inquirer.confirm(
        message="Confirm installation?", default=True
    ).execute()

    return confirm
