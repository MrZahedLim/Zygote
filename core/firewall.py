"""UFW firewall helpers – open ports based on selected tools."""

import subprocess

from rich.console import Console

from core.logger import get_logger

console = Console()
logger = get_logger()

# tool key → list of UFW rules to allow
PORT_MAP: dict[str, list[str]] = {
    "nginx":      ["80/tcp", "443/tcp"],
    "apache2":    ["80/tcp", "443/tcp"],
    "mysql":      ["3306/tcp"],
    "mariadb":    ["3306/tcp"],
    "postgresql":  ["5432/tcp"],
    "redis":      ["6379/tcp"],
    "docker":     [],          # Docker manages its own iptables
    "certbot":    ["80/tcp", "443/tcp"],
}


def configure_firewall(selected: list[str]):
    """Enable UFW (if not already) and open ports for selected tools."""
    console.print("\n[bold cyan]Configuring UFW firewall...[/bold cyan]")

    # Ensure UFW is installed
    subprocess.run(
        ["apt-get", "install", "-y", "ufw"],
        capture_output=True,
    )

    # Collect unique ports
    ports: set[str] = set()
    for tool in selected:
        ports.update(PORT_MAP.get(tool, []))

    # Always allow SSH so we don't lock the user out
    ports.add("22/tcp")

    for port in sorted(ports):
        result = subprocess.run(
            ["ufw", "allow", port],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            console.print(f"  [green]✓[/green] Allowed {port}")
            logger.info("UFW: allowed %s", port)
        else:
            console.print(f"  [red]✗[/red] Failed to allow {port}")
            logger.error("UFW: failed to allow %s – %s", port, result.stderr.strip())

    # Enable UFW non-interactively
    subprocess.run(
        ["ufw", "--force", "enable"],
        capture_output=True,
    )
    console.print("  [green]✓[/green] UFW enabled")
    logger.info("UFW enabled")
