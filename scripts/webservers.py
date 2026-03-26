"""Installation logic for web servers: Nginx, Apache2."""

import subprocess

from rich.console import Console

from core.checks import is_installed
from core.logger import get_logger

console = Console()
logger = get_logger()


def install_nginx() -> bool:
    """Install and start Nginx. Returns True on success."""
    pkg = "nginx"
    if is_installed(pkg):
        subprocess.run(["systemctl", "enable", "--now", pkg], capture_output=True)
        console.print(f"  [yellow]⏭[/yellow]  {pkg} is already installed – ensured enabled & started")
        logger.info("%s already installed – ensured enabled", pkg)
        return True

    console.print(f"  [cyan]⬇[/cyan]  Installing {pkg}...")
    result = subprocess.run(
        ["apt-get", "install", "-y", pkg],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print(f"  [red]✗[/red]  Failed to install {pkg}")
        logger.error("FAIL %s – %s", pkg, result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", pkg], capture_output=True)
    console.print(f"  [green]✓[/green]  {pkg} installed & started")
    logger.info("OK %s installed", pkg)
    return True


def install_apache2() -> bool:
    """Install and start Apache2. Returns True on success."""
    pkg = "apache2"
    if is_installed(pkg):
        subprocess.run(["systemctl", "enable", "--now", pkg], capture_output=True)
        console.print(f"  [yellow]⏭[/yellow]  {pkg} is already installed – ensured enabled & started")
        logger.info("%s already installed – ensured enabled", pkg)
        return True

    console.print(f"  [cyan]⬇[/cyan]  Installing {pkg}...")
    result = subprocess.run(
        ["apt-get", "install", "-y", pkg],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print(f"  [red]✗[/red]  Failed to install {pkg}")
        logger.error("FAIL %s – %s", pkg, result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", pkg], capture_output=True)
    console.print(f"  [green]✓[/green]  {pkg} installed & started")
    logger.info("OK %s installed", pkg)
    return True
