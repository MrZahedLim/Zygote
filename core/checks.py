"""Pre-flight checks: sudo privileges and Ubuntu detection."""

import os
import subprocess
import sys

from rich.console import Console

console = Console()


def check_sudo() -> bool:
    """Return True if the current user has root/sudo privileges."""
    return os.geteuid() == 0


def check_ubuntu() -> tuple[bool, str]:
    """Return (is_ubuntu, version_id) by reading /etc/os-release."""
    try:
        result = subprocess.run(
            ["lsb_release", "-si"],
            capture_output=True,
            text=True,
            check=True,
        )
        distro = result.stdout.strip()

        result_ver = subprocess.run(
            ["lsb_release", "-sr"],
            capture_output=True,
            text=True,
            check=True,
        )
        version = result_ver.stdout.strip()

        return distro.lower() == "ubuntu", version
    except FileNotFoundError:
        # Fallback: parse /etc/os-release
        try:
            with open("/etc/os-release") as f:
                lines = {
                    k: v.strip('"')
                    for line in f
                    if "=" in line
                    for k, v in [line.strip().split("=", 1)]
                }
            is_ubuntu = lines.get("ID", "").lower() == "ubuntu"
            version = lines.get("VERSION_ID", "unknown")
            return is_ubuntu, version
        except FileNotFoundError:
            return False, "unknown"


def is_installed(package: str) -> bool:
    """Check if a package/service is already installed via dpkg."""
    result = subprocess.run(
        ["dpkg", "-s", package],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def is_service_active(service: str) -> bool:
    """Check if a systemd service is active."""
    result = subprocess.run(
        ["systemctl", "is-active", "--quiet", service],
        capture_output=True,
    )
    return result.returncode == 0


def run_preflight():
    """Run all pre-flight checks.  Exit on failure."""
    console.print("\n[bold cyan]═══ Zygote DevOps Installer ═══[/bold cyan]\n")
    console.print("[bold]Running pre-flight checks...[/bold]\n")

    # 1. sudo
    if not check_sudo():
        console.print("[bold red]✗[/bold red] This tool must be run with sudo / as root.")
        console.print("  Run: [green]sudo python3 zygote.py[/green]")
        sys.exit(1)
    console.print("[bold green]✓[/bold green] Running as root / sudo")

    # 2. Ubuntu
    is_ubuntu, version = check_ubuntu()
    if not is_ubuntu:
        console.print("[bold red]✗[/bold red] This tool only supports Ubuntu.")
        sys.exit(1)
    console.print(f"[bold green]✓[/bold green] Ubuntu {version} detected")

    supported = ("22.04", "24.04")
    if version not in supported:
        console.print(
            f"[yellow]⚠ Ubuntu {version} is not officially tested. "
            f"Supported: {', '.join(supported)}[/yellow]"
        )

    console.print()
    return version
