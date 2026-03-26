# Zygote – DevOps Server Installer

A **CLI-based interactive installer** for Ubuntu Server (22.04 / 24.04).  
Select the tools you need, confirm once, and Zygote handles everything — install, enable, harden, firewall.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Ubuntu](https://img.shields.io/badge/ubuntu-22.04%20%7C%2024.04-orange)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Quick Start (One-liner)

SSH into your Ubuntu server and run:

```bash
curl -fsSL https://raw.githubusercontent.com/MrZahedLim/Zygote/main/setup.sh | sudo bash
```

That's it. The script will clone the repo, install dependencies, and launch the interactive menu.

---

## Manual Setup

```bash
git clone https://github.com/MrZahedLim/Zygote.git
cd Zygote
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo python3 zygote.py
```

---

## Features

| Category    | Tools                                |
|-------------|--------------------------------------|
| Web Servers | Nginx, Apache2                       |
| Databases   | MySQL, MariaDB, PostgreSQL           |
| Extras      | Redis, Docker (official), Certbot    |

- **Interactive checkbox menu** — pick only what you need
- **Idempotent** — skips already-installed services, always ensures `systemctl enable`
- **Auto-hardening** — MySQL/MariaDB `secure_installation` via SQL
- **Auto-enable** — every service is `systemctl enable --now` (survives reboot)
- **Certbot timer** — auto-renew SSL enabled automatically
- **UFW firewall** — opens only the required ports (+ SSH 22 always)
- **Logs** — full report saved to `setup_report.log`

---

## Usage Tutorial

### Step 1: Connect to your server

SSH into your Ubuntu server:

```bash
ssh root@your-server-ip
# or
ssh your-user@your-server-ip
```

### Step 2: Run the installer

**Option A — One-liner (recommended):**

```bash
curl -fsSL https://raw.githubusercontent.com/MrZahedLim/Zygote/main/setup.sh | sudo bash
```

**Option B — Manual clone:**

```bash
sudo apt update && sudo apt install -y git python3 python3-venv
git clone https://github.com/MrZahedLim/Zygote.git
cd Zygote
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo python3 zygote.py
```

### Step 3: Select your tools

You'll see an interactive checkbox menu:

```
? Select tools to install (Space to toggle, Enter to confirm):
  ── Web Servers ──
  ○ Nginx
  ○ Apache2
  ── Databases ──
  ○ MySQL
  ○ MariaDB
  ○ PostgreSQL
  ── Extras ──
  ○ Redis
  ○ Docker
  ○ Certbot (SSL)
```

- Use **↑ / ↓** arrow keys to navigate
- Press **Space** to toggle a selection on/off
- Press **Enter** to confirm your choices

### Step 4: Review and confirm

A summary table will appear:

```
┌───────────────────────┐
│  Installation Summary │
├───┬───────────────────┤
│ # │ Tool              │
├───┼───────────────────┤
│ 1 │ Nginx             │
│ 2 │ PostgreSQL        │
│ 3 │ Redis             │
│ 4 │ Docker            │
│ 5 │ Certbot (SSL)     │
└───┴───────────────────┘

? Confirm installation? (Y/n):
```

Type **y** and press Enter to proceed.

### Step 5: Sit back

Zygote will:
1. Run `apt update`
2. Install each tool silently (no prompts)
3. Enable and start all services (`systemctl enable --now`)
4. Secure MySQL/MariaDB automatically (remove anonymous users, test DB, remote root)
5. Configure UFW firewall (open required ports + SSH)
6. Show a final report

### Step 6: Check results

After completion, you'll see:

```
╭──────── Installation Report ────────╮
│  ✓ Nginx                            │
│  ✓ PostgreSQL                       │
│  ✓ Redis                            │
│  ✓ Docker                           │
│  ✓ Certbot (SSL)                    │
│                                     │
│  Completed in 42.3s                 │
│  Log: setup_report.log              │
╰─────────────────────────────────────╯
```

Full details are saved in `setup_report.log`:

```bash
cat /opt/zygote/setup_report.log
```

### Step 7: Verify services

Check that everything is running:

```bash
# Check service status
systemctl status nginx
systemctl status postgresql
systemctl status redis-server
systemctl status docker

# Check open firewall ports
sudo ufw status

# Check Docker
docker --version
docker compose version
```

---

## Re-running Zygote

Zygote is **idempotent** — you can run it again anytime. It will skip already-installed tools and ensure all services are enabled.

```bash
# Re-run via one-liner (pulls latest changes)
curl -fsSL https://raw.githubusercontent.com/MrZahedLim/Zygote/main/setup.sh | sudo bash

# Or if already cloned
cd /opt/zygote
source .venv/bin/activate
sudo python3 zygote.py
```

---

## Firewall Ports

Zygote automatically configures UFW based on your selection:

| Tool       | Ports Opened      |
|------------|-------------------|
| SSH        | 22/tcp (always)   |
| Nginx      | 80/tcp, 443/tcp   |
| Apache2    | 80/tcp, 443/tcp   |
| MySQL      | 3306/tcp          |
| MariaDB    | 3306/tcp          |
| PostgreSQL | 5432/tcp          |
| Redis      | 6379/tcp          |
| Certbot    | 80/tcp, 443/tcp   |
| Docker     | (manages its own) |

---

## Project Structure

```
Zygote/
├── zygote.py               # Main entry point
├── setup.sh                # One-liner bootstrap script
├── requirements.txt
├── core/
│   ├── checks.py           # Sudo & OS verification
│   ├── menu.py             # Interactive checkbox selection
│   ├── firewall.py         # UFW port management
│   └── logger.py           # Log file handling
├── scripts/
│   ├── webservers.py       # Nginx, Apache2
│   ├── databases.py        # MySQL, MariaDB, PostgreSQL
│   └── extras.py           # Redis, Docker, Certbot
└── setup_report.log        # Generated after run
```

---

## Requirements

- Ubuntu 22.04 or 24.04
- Python 3.10+
- Root / sudo access
- Internet connection

---

## Pushing to GitHub

If you're contributing or forking:

```bash
git clone https://github.com/MrZahedLim/Zygote.git
cd Zygote
# make your changes
git add .
git commit -m "your changes"
git push origin main
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `Permission denied` | Run with `sudo` |
| `Not Ubuntu` error | Zygote only supports Ubuntu 22.04/24.04 |
| Service not starting | Check `journalctl -u <service> -n 50` |
| Port conflict | Check `ss -tlnp \| grep <port>` |
| Re-run fails | Delete `/opt/zygote` and run one-liner again |

---

## License

MIT
