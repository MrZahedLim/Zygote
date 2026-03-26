"""Installation logic for extras: Redis, Docker, Certbot."""

import subprocess

from rich.console import Console

from core.checks import is_installed
from core.logger import get_logger

console = Console()
logger = get_logger()


# ── Redis ──────────────────────────────────────────────────────
def install_redis() -> bool:
    pkg = "redis-server"
    svc = "redis-server"
    if is_installed(pkg):
        subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
        console.print("  [yellow]⏭[/yellow]  Redis is already installed – ensured enabled & started")
        logger.info("Redis already installed – ensured enabled")
        return True

    console.print("  [cyan]⬇[/cyan]  Installing Redis...")
    result = subprocess.run(
        ["apt-get", "install", "-y", pkg],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print("  [red]✗[/red]  Failed to install Redis")
        logger.error("FAIL Redis – %s", result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
    console.print("  [green]✓[/green]  Redis installed & started")
    logger.info("OK Redis installed")
    return True


# ── Docker (official repo) ─────────────────────────────────────
def install_docker() -> bool:
    svc = "docker"
    if is_installed("docker-ce"):
        subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
        console.print("  [yellow]⏭[/yellow]  Docker is already installed – ensured enabled & started")
        logger.info("Docker already installed – ensured enabled")
        return True

    console.print("  [cyan]⬇[/cyan]  Installing Docker (official repo)...")

    # 1. Dependencies
    subprocess.run(
        ["apt-get", "install", "-y",
         "ca-certificates", "curl", "gnupg", "lsb-release"],
        capture_output=True,
        text=True,
    )

    # 2. Add Docker GPG key
    subprocess.run(["mkdir", "-p", "/etc/apt/keyrings"], capture_output=True)
    dl = subprocess.run(
        ["curl", "-fsSL", "https://download.docker.com/linux/ubuntu/gpg"],
        capture_output=True,
    )
    if dl.returncode == 0:
        subprocess.run(
            ["gpg", "--dearmor", "--yes", "-o", "/etc/apt/keyrings/docker.gpg"],
            input=dl.stdout,
            capture_output=True,
        )

    # 3. Add repo
    arch = subprocess.run(
        ["dpkg", "--print-architecture"],
        capture_output=True, text=True,
    ).stdout.strip()

    codename = subprocess.run(
        ["lsb_release", "-cs"],
        capture_output=True, text=True,
    ).stdout.strip()

    repo_line = (
        f"deb [arch={arch} signed-by=/etc/apt/keyrings/docker.gpg] "
        f"https://download.docker.com/linux/ubuntu {codename} stable"
    )
    with open("/etc/apt/sources.list.d/docker.list", "w") as f:
        f.write(repo_line + "\n")

    subprocess.run(["apt-get", "update"], capture_output=True)

    # 4. Install
    result = subprocess.run(
        ["apt-get", "install", "-y",
         "docker-ce", "docker-ce-cli", "containerd.io",
         "docker-buildx-plugin", "docker-compose-plugin"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print("  [red]✗[/red]  Failed to install Docker")
        logger.error("FAIL Docker – %s", result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
    console.print("  [green]✓[/green]  Docker installed & started")
    logger.info("OK Docker installed (docker-ce)")
    return True


# ── Certbot ────────────────────────────────────────────────────
def install_certbot() -> bool:
    pkg = "certbot"
    if is_installed(pkg):
        subprocess.run(["systemctl", "enable", "--now", "certbot.timer"], capture_output=True)
        console.print("  [yellow]⏭[/yellow]  Certbot is already installed – ensured auto-renew timer enabled")
        logger.info("Certbot already installed – ensured timer enabled")
        return True

    console.print("  [cyan]⬇[/cyan]  Installing Certbot...")
    result = subprocess.run(
        ["apt-get", "install", "-y", pkg, "python3-certbot-nginx", "python3-certbot-apache"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print("  [red]✗[/red]  Failed to install Certbot")
        logger.error("FAIL Certbot – %s", result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", "certbot.timer"], capture_output=True)
    console.print("  [green]✓[/green]  Certbot installed & auto-renew timer enabled")
    logger.info("OK Certbot installed, certbot.timer enabled")
    return True
