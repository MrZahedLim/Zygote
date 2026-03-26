#!/usr/bin/env python3
"""
Zygote – CLI DevOps Installer for Ubuntu Server
================================================
Interactive checkbox-based tool selector that silently installs
and configures everything in one shot.

Usage:
    sudo python3 zygote.py
"""

import subprocess
import sys
import time
from typing import Callable

from rich.console import Console
from rich.panel import Panel

from core.checks import run_preflight
from core.firewall import configure_firewall
from core.logger import get_logger, write_header
from core.menu import prompt_selection, show_summary, LABELS

from scripts.webservers import install_nginx, install_apache2
from scripts.databases import install_mysql, install_mariadb, install_postgresql
from scripts.extras import install_redis, install_docker, install_certbot

console = Console()

# Maps a selection key → its installer function
INSTALLERS: dict[str, Callable[[], bool]] = {
    "nginx":       install_nginx,
    "apache2":     install_apache2,
    "mysql":       install_mysql,
    "mariadb":     install_mariadb,
    "postgresql":  install_postgresql,
    "redis":       install_redis,
    "docker":      install_docker,
    "certbot":     install_certbot,
}


def apt_update():
    """Run apt-get update before any installations."""
    console.print("[bold cyan]Updating package index...[/bold cyan]")
    result = subprocess.run(
        ["apt-get", "update", "-y"],
        capture_output=True,
        text=True,
    )
    logger = get_logger()
    if result.returncode == 0:
        console.print("[green]✓[/green] Package index updated\n")
        logger.info("apt-get update – OK")
    else:
        console.print("[red]✗[/red] apt-get update failed (continuing anyway)")
        logger.warning("apt-get update failed – %s", result.stderr.strip())


def main():
    # ── Pre-flight ──
    version = run_preflight()

    # ── Interactive selection ──
    selected = prompt_selection()

    # ── Review & confirm ──
    if not show_summary(selected):
        sys.exit(0)

    # ── Begin installation ──
    write_header()
    logger = get_logger()
    logger.info("Ubuntu %s | Selected: %s", version, ", ".join(selected))

    start = time.time()
    apt_update()

    results: dict[str, bool] = {}
    console.print("[bold cyan]Installing selected tools...[/bold cyan]\n")

    for key in selected:
        installer = INSTALLERS.get(key)
        if installer:
            results[key] = installer()
        else:
            console.print(f"  [red]✗[/red]  Unknown tool key: {key}")
            logger.error("Unknown tool key: %s", key)
            results[key] = False

    # ── Firewall ──
    configure_firewall(selected)

    # ── Summary ──
    elapsed = time.time() - start
    ok = [k for k, v in results.items() if v]
    fail = [k for k, v in results.items() if not v]

    logger.info("Completed in %.1fs – OK: %s | FAIL: %s", elapsed, ok, fail)

    console.print()
    summary_lines = []
    for key in selected:
        label = LABELS.get(key, key)
        if results.get(key):
            summary_lines.append(f"[green]  ✓ {label}[/green]")
        else:
            summary_lines.append(f"[red]  ✗ {label}[/red]")

    summary_text = "\n".join(summary_lines)
    summary_text += f"\n\n[dim]Completed in {elapsed:.1f}s[/dim]"
    summary_text += "\n[dim]Log: setup_report.log[/dim]"

    console.print(Panel(summary_text, title="[bold]Installation Report[/bold]", border_style="cyan"))


if __name__ == "__main__":
    main()
