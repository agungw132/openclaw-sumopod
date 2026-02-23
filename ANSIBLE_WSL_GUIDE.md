# Ansible WSL Debian Guide

## Overview

This guide explains how to run Ansible using WSL (Windows Subsystem for Linux) with Debian distribution.

## Setup WSL Debian

1.  **Install Debian**: `wsl --install -d Debian`
2.  **Install Ansible**:
    ```bash
    sudo apt update && sudo apt install -y python3-pip python3-venv sshpass
    pip3 install ansible --break-system-packages
    ```

## Running Ansible

### Run Playbook

All commands are run from Windows PowerShell in the project root:

```powershell
# Run Deployment
wsl -d Debian bash -c "cd <PROJECT_PATH>/ansible && export ANSIBLE_HOST_KEY_CHECKING=False && ansible-playbook -i inventory/dynamic_env.py site.yml"
```

`inventory/dynamic_env.py` reads `<PROJECT_PATH>/.env` automatically.  
Optional override: set `OPENCLAW_ENV_FILE=/path/to/your.env` before running `ansible-playbook`.

## Playbook Structure (Role Order)

The `site.yml` follows a specific sequence:

1.  **common**: Basic setup, ping test, and hostname configuration.
2.  **firewall**: Locks down the system by allowing only SSH and trusted administrator IPs.

## Troubleshooting

### .env Line Endings (CRLF vs LF)
If you encounter errors like `\r: command not found` when loading `.env` in WSL, convert the file to LF format using PowerShell:
```powershell
(Get-Content .env) -join "`n" + "`n" | Set-Content -NoNewline .env
```

### SSH Connection Issues (Fresh Images)
If you hard-reset your servers, old host keys will cause "REMOTE HOST IDENTIFICATION HAS CHANGED" errors. Clear them in WSL:
```bash
ssh-keygen -f '/root/.ssh/known_hosts' -R '<SERVER_IP>'
```
