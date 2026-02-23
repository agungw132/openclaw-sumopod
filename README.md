# 🚀 SumoPod Server Fleet

![Ansible](https://img.shields.io/badge/ansible-%231A1918.svg?style=for-the-badge&logo=ansible&logoColor=white)
![Node.js](https://img.shields.io/badge/node.js-v24-green?style=for-the-badge&logo=node.js)
![Ubuntu](https://img.shields.io/badge/ubuntu-%23E9431F.svg?style=for-the-badge&logo=ubuntu&logoColor=white)
![OpenCloudOS](https://img.shields.io/badge/OpenCloudOS-9.4-blue?style=for-the-badge)

Automated deployment and management of server fleets using Ansible, featuring automated OpenClaw installation and secure configuration management.

---

## ✨ Key Features

*   **🦞 OpenClaw Ready**: Automated installation of Node.js 24 and OpenClaw (v2026.2.15).
*   **🤖 Multi-Provider AI**: Native support for SumoPod AI, Google Gemini, and Anthropic Claude with dynamic model discovery.
*   **💾 Git Auto-Backup**: Automated hourly pushes of your workspace and configuration to a private GitHub repository.
*   **🛡️ Safe Deployment**: Smart update logic that preserves changes made via the OpenClaw UI by default.
*   **👤 Personality Sync**: Automated deployment of User, Identity, Soul, and Tool profiles to the agent workspace.
*   **🛡️ Security Hardened**: Automated `firewalld`/`ufw` configuration and secure local SSH tunneling.

---

## 🚀 Getting Started

### 1️⃣ Prerequisites
*   **OS**: Windows 10/11 with WSL2 enabled.
*   **Linux Distro**: Debian (WSL).

#### 🛠️ Installing WSL Debian & Ansible
If you don't have WSL Debian set up yet, run these commands in **PowerShell (Administrator)**:

1.  **Install Debian**:
    ```powershell
    wsl --install -d Debian
    ```
    *Restart your computer if prompted.*

2.  **Initialize Debian**: Open the "Debian" app from your Start menu and set your username/password.

3.  **Install Ansible & Tools**:
    Inside the Debian terminal, run:
    ```bash
    sudo apt update && sudo apt install -y python3-pip python3-venv sshpass
    pip3 install ansible --break-system-packages
    ```

### 2️⃣ Configuration
Copy the template and fill in your server details:
```powershell
copy .env.template .env
# Edit .env with your IPs, Passwords, and API Keys
```

#### 🔑 Generating GitHub Token (for Auto-Backup)
To enable automated hourly backups to your private repository:
1.  Go to [GitHub Settings > Developer settings](https://github.com/settings/tokens).
2.  Select **Tokens (classic)** > **Generate new token (classic)**.
3.  Give it a name (e.g., `OpenClaw Server Backup`) and check the **`repo`** scope.
4.  Copy the generated token and paste it into `.env` as `GIT_ACCESS_TOKEN`.

#### 🛡️ Safe Deployment vs. Forced Updates
By default, Ansible will **not** overwrite your `openclaw.json` or profile files if they already exist on the server. This protects changes you make via the Control UI.
*   To force-push your `.env` config to the server: Set `OPENCLAW_FORCE_CONFIG=true`.
*   To force-push your `.env` profiles to the server: Set `OPENCLAW_FORCE_PROFILES=true`.

### 3️⃣ Deployment
Run the full automated setup via Ansible:
```powershell
# Run the deployment from Windows Terminal (PowerShell)
wsl -d Debian bash -c "cd ansible && export ANSIBLE_HOST_KEY_CHECKING=False && ansible-playbook -i inventory/dynamic_env.py site.yml"
```

---

## 🔗 Accessing OpenClaw UI

OpenClaw is bound to `loopback` for security. The Ansible playbook automatically establishes a secure SSH tunnel to your local machine if `SSL_TUNNEL_LOCAL_ENABLED=true` is set in your `.env`.

Once the playbook completes, simply visit: **http://localhost:18789**

---

## ⚙️ Environment Variables Reference

The `.env` file controls all aspects of the deployment. Below is a breakdown of the available variables:

### 🛡️ Connectivity & Security
*   **Auto-IP Detection**: Ansible automatically detects your local public IP via `https://ip.me` to configure firewall access. You no longer need to provide `FIREWALL_TRUSTED_IP`.
*   `SSL_TUNNEL_LOCAL_ENABLED`: (true/false) When true, Ansible will automatically create an SSH tunnel from your local machine to the server so you can access the UI at `localhost:18789`.

### 🤖 Model Credentials
*   `SUMOPOD_AI_BASE_URL`: The API endpoint for SumoPod AI.
*   `SUMOPOD_AI_API_KEY`: Your SumoPod API key.
*   `GOOGLE_GEMINI_API_KEY`: Your Google Gemini API key.
*   `ANTHROPIC_CLAUDE_API_KEY`: Your Anthropic API key.

### 🦞 OpenClaw Core
*   `OPENCLAW_VERSION`: The specific version of OpenClaw to install (e.g., `2026.2.15`). If left empty, it defaults to `latest`.
*   `OPENCLAW_GATEWAY_TOKEN`: The secret token used to authenticate with the OpenClaw Control UI.

### 👤 Agent 1 Configuration
*   `OPENCLAW_AGENT1_WORKSPACE`: The name of the workspace directory (default: `workspace`).
*   `OPENCLAW_AGENT1_PROVIDERS`: Comma-separated list of enabled providers (e.g., `SUMOPOD_AI,GOOGLE_GEMINI`).
*   `OPENCLAW_AGENT1_USER_PROFILE`: Multiline text for the `USER.md` profile.
*   `OPENCLAW_AGENT1_IDENTITY_PROFILE`: Multiline text for the `IDENTITY.md` profile.
*   `OPENCLAW_AGENT1_AGENTS_PROFILE`: Multiline text for the `AGENTS.md` instructions.
*   `OPENCLAW_AGENT1_SOUL_PROFILE`: Multiline text for the `SOUL.md` persona.
*   `OPENCLAW_AGENT1_TOOLS_PROFILE`: Multiline text for the `TOOLS.md` local notes.
*   `OPENCLAW_AGENT1_HEARTBEAT_PROFILE`: Multiline text for the `HEARTBEAT.md` checklist.

### 💾 Git & Backup
*   `OPENCLAW_GIT_ENABLED`: (true/false) Enables Git version control for the `~/.openclaw` directory.
*   `OPENCLAW_GIT_SYNC_PERIOD`: How often (in minutes) the auto-backup cron job runs (default: `10`).
*   `GIT_USER_NAME`: Name used for Git commits on the server.
*   `GIT_USER_EMAIL`: Email used for Git commits on the server.
*   `GIT_REMOTE_URL`: The URL of your private GitHub repository for backups.
*   `GIT_ACCESS_TOKEN`: Your GitHub Personal Access Token (PAT) with `repo` scope.

### 🛡️ Ansible Behavior
*   `OPENCLAW_FORCE_CONFIG`: (true/false) If true, Ansible will overwrite `openclaw.json` on every run. If false, it preserves UI-made changes.
*   `OPENCLAW_FORCE_PROFILES`: (true/false) If true, Ansible will overwrite all `.md` profiles in the workspace.

### 🖥️ SERVER Configuration
*   `SERVER_HOSTNAME`: The desired system hostname.
*   `SERVER_PUBLIC_IP_ADDRESS`: The IP of your server.
*   `SERVER_USERNAME`: Usually `root`.
*   `SERVER_PASSWORD`: The SSH password for the server.

---

## 📂 Repository Structure

*   `ansible/` - Core automation logic.
    *   `roles/openclaw/` - Manages Node.js, OpenClaw, and its configs.
    *   `roles/openclaw/files/nodes/` - **Host-specific** files (WhatsApp sessions, unique identities).
*   `SERVER_CONFIGURATION.md` - Detailed fleet status and history.

---

## 📄 License
This project is for internal server management. All rights reserved.
