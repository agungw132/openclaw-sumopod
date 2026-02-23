# Ansible Infrastructure

This directory contains the automated configuration for the SumoPod server fleet.

## Inventory System

Instead of a static file, we use a **Dynamic Inventory** script:
- `inventory/dynamic_env.py`: Parses environment variables with the prefix `SERVER_`, `SUMOPOD_AI_`, and `OPENCLAW_`, and automatically loads values from the project `.env` file (exported shell vars still take precedence).

## Roles

| Role | Description |
|------|-------------|
| **common** | Sets system hostname, performs ping tests, and gathers system facts. |
| **openclaw** | Upgrades Node.js to v24, installs OpenClaw, and configures the core gateway. |
| **firewall** | Configures `firewalld`/`ufw` to allow SSH and OpenClaw ports. |

## OpenClaw Configuration

The `openclaw` role provides a generic setup:
- **Node.js**: Automatically installs Node.js 24.
- **OpenClaw**: Installs the latest global package.
- **Persistence**: Creates standard directory structure in `~/.openclaw`.
- **Identity**: On first run, the OpenClaw binary will automatically generate its unique `device.json` and identity files on the server. These are intentionally **not** managed by Ansible to keep the role generic.
- **Templating**: `openclaw.json.j2` is used to dynamically inject user paths and tokens from the `.env` file.
