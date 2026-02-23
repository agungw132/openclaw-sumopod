# Server Configuration Documentation

This document tracks the automated configurations for the server fleet.

## Fleet Status

| Server Hostname | Public IP | OS / Distribution | OpenClaw Status |
|-----------------|-----------|-------------------|-----------------|
| <SERVER_1_HOSTNAME> | <PUBLIC_IP_1> | OpenCloudOS 9.4 | Installed (v2026.2.15) |
| <SERVER_2_HOSTNAME> | <PUBLIC_IP_2> | OpenCloudOS 9.4 | Node.js 24 Ready |
| <SERVER_3_HOSTNAME> | <PUBLIC_IP_3> | OpenCloudOS 9.4 | Node.js 24 Ready |

---

## Configuration History

### 2026-02-16: Node.js 24 & Full Suite Integration

#### 1. Runtime & Binary
- **Node.js**: Upgraded to **v24** for better performance and latest features.
- **OpenClaw**: Locked to **v2026.2.15** via `.env` variable management.
- **Systemd**: Standardized on user-level systemd units with absolute pathing.

#### 2. Multi-Provider AI
- **Providers**: Integrated SumoPod, Google Gemini, and Anthropic Claude.
- **Dynamic Discovery**: The deployment process now fetches available models in real-time from provider APIs to populate the configuration.

#### 3. Backup & Persistence
- **Git Integration**: The entire `~/.openclaw` directory is now a Git repository.
- **Auto-Backup**: An hourly cron job automatically pushes configuration and workspace changes to a private GitHub repo.
- **Safe Update**: Implemented a "skip-on-exist" logic to prevent Ansible from overwriting UI-driven changes unless forced.

#### 4. Security & Access
- **SSH Access**: Port 22 explicitly allowed.
- **Local Tunnel**: Automated local port forwarding (18789) via Ansible.
- **Firewall**: Zone-based management using `firewalld` (root) or `ufw` (ubuntu).

---

## Ansible Infrastructure

- **Role Execution Order**: `common` -> `openclaw` -> `firewall`.
- **Inventory**: Dynamic Python script parses `.env` including `SUMOPOD_AI` and `OPENCLAW` tokens.

## Quick Start (WSL Debian)

```powershell
# Run full setup
wsl -d Debian bash -c "cd <PROJECT_PATH>/ansible && ansible-playbook -i inventory/dynamic_env.py site.yml"
```
