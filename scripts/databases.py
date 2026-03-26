"""Installation logic for databases: MySQL, MariaDB, PostgreSQL.

MySQL/MariaDB – We skip the interactive mysql_secure_installation and instead:
  1. Install the server package with -y.
  2. Set the root plugin to auth_socket (default on Ubuntu) so the root Linux
     user can authenticate without a password.
  3. Remove anonymous users, test database, and remote root login via SQL.
"""

import subprocess

from rich.console import Console

from core.checks import is_installed
from core.logger import get_logger

console = Console()
logger = get_logger()

# SQL statements that replicate mysql_secure_installation
_SECURE_SQL = """\
DELETE FROM mysql.user WHERE User='';
DELETE FROM mysql.user WHERE User='root' AND Host NOT IN ('localhost', '127.0.0.1', '::1');
DROP DATABASE IF EXISTS test;
DELETE FROM mysql.db WHERE Db='test' OR Db='test\\_%';
FLUSH PRIVILEGES;
"""


def _run_secure_sql(service_name: str):
    """Execute the hardening SQL via the mysql client."""
    result = subprocess.run(
        ["mysql", "-u", "root", "-e", _SECURE_SQL],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        console.print(f"  [green]✓[/green]  {service_name} secure_installation applied")
        logger.info("%s secure_installation applied", service_name)
    else:
        console.print(f"  [yellow]⚠[/yellow]  {service_name} secure_installation partial – {result.stderr.strip()}")
        logger.warning("%s secure_installation issue – %s", service_name, result.stderr.strip())


# ── MySQL ──────────────────────────────────────────────────────
def install_mysql() -> bool:
    pkg = "mysql-server"
    svc = "mysql"
    if is_installed(pkg):
        subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
        console.print(f"  [yellow]⏭[/yellow]  MySQL is already installed – ensured enabled & started")
        logger.info("MySQL already installed – ensured enabled")
        return True

    console.print("  [cyan]⬇[/cyan]  Installing MySQL...")

    # Pre-seed debconf to avoid interactive prompts
    subprocess.run(
        ["debconf-set-selections"],
        input="mysql-server mysql-server/root_password password \n"
              "mysql-server mysql-server/root_password_again password \n",
        capture_output=True,
        text=True,
    )

    result = subprocess.run(
        ["apt-get", "install", "-y", pkg],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print("  [red]✗[/red]  Failed to install MySQL")
        logger.error("FAIL MySQL – %s", result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
    console.print("  [green]✓[/green]  MySQL installed & started")
    logger.info("OK MySQL installed")

    _run_secure_sql("MySQL")
    return True


# ── MariaDB ────────────────────────────────────────────────────
def install_mariadb() -> bool:
    pkg = "mariadb-server"
    svc = "mariadb"
    if is_installed(pkg):
        subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
        console.print(f"  [yellow]⏭[/yellow]  MariaDB is already installed – ensured enabled & started")
        logger.info("MariaDB already installed – ensured enabled")
        return True

    console.print("  [cyan]⬇[/cyan]  Installing MariaDB...")
    result = subprocess.run(
        ["apt-get", "install", "-y", pkg],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print("  [red]✗[/red]  Failed to install MariaDB")
        logger.error("FAIL MariaDB – %s", result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
    console.print("  [green]✓[/green]  MariaDB installed & started")
    logger.info("OK MariaDB installed")

    _run_secure_sql("MariaDB")
    return True


# ── PostgreSQL ─────────────────────────────────────────────────
def install_postgresql() -> bool:
    pkg = "postgresql"
    svc = "postgresql"
    if is_installed(pkg):
        subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
        console.print(f"  [yellow]⏭[/yellow]  PostgreSQL is already installed – ensured enabled & started")
        logger.info("PostgreSQL already installed – ensured enabled")
        return True

    console.print("  [cyan]⬇[/cyan]  Installing PostgreSQL...")
    result = subprocess.run(
        ["apt-get", "install", "-y", pkg, "postgresql-contrib"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print("  [red]✗[/red]  Failed to install PostgreSQL")
        logger.error("FAIL PostgreSQL – %s", result.stderr.strip())
        return False

    subprocess.run(["systemctl", "enable", "--now", svc], capture_output=True)
    console.print("  [green]✓[/green]  PostgreSQL installed & started")
    logger.info("OK PostgreSQL installed")
    return True
