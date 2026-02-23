#!/usr/bin/env python3
import json
import os
import re
from pathlib import Path

ASSIGNMENT_PATTERN = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)=(.*)$')
SERVER_IP_PATTERN = re.compile(r'^SERVER_PUBLIC_IP_ADDRESS(?:_(\d+))?$')


def _has_unescaped_closing_quote(value, quote_char):
    if not value.endswith(quote_char):
        return False
    backslash_count = 0
    index = len(value) - 2
    while index >= 0 and value[index] == '\\':
        backslash_count += 1
        index -= 1
    return backslash_count % 2 == 0


def _decode_double_quoted(value):
    escape_map = {
        'n': '\n',
        'r': '\r',
        't': '\t',
        '\\': '\\',
        '"': '"',
        '$': '$',
        '`': '`',
    }
    decoded = []
    index = 0
    while index < len(value):
        current = value[index]
        if current == '\\' and index + 1 < len(value):
            nxt = value[index + 1]
            if nxt in escape_map:
                decoded.append(escape_map[nxt])
                index += 2
                continue
        decoded.append(current)
        index += 1
    return ''.join(decoded)


def _parse_env_file(env_path):
    parsed = {}
    if not env_path.is_file():
        return parsed

    lines = env_path.read_text(encoding='utf-8').splitlines()
    line_index = 0

    while line_index < len(lines):
        raw_line = lines[line_index].strip()
        line_index += 1

        if not raw_line or raw_line.startswith('#'):
            continue

        match = ASSIGNMENT_PATTERN.match(raw_line)
        if not match:
            continue

        key, raw_value = match.group(1), match.group(2).strip()
        value = raw_value

        if value and value[0] in ('"', "'"):
            quote_char = value[0]
            collected = [value[1:]]

            while collected:
                current = collected[-1]
                if _has_unescaped_closing_quote(current, quote_char):
                    collected[-1] = current[:-1]
                    break
                if line_index >= len(lines):
                    break
                collected.append(lines[line_index])
                line_index += 1

            value = '\n'.join(collected)
            if quote_char == '"':
                value = _decode_double_quoted(value)
        else:
            value = value.split(' #', 1)[0].strip()

        parsed[key] = value

    return parsed


def _load_env_values():
    script_path = Path(__file__).resolve()
    project_root = script_path.parent.parent.parent

    explicit_env_file = os.environ.get('OPENCLAW_ENV_FILE', '').strip()
    if explicit_env_file:
        return _parse_env_file(Path(explicit_env_file))

    for candidate in (Path.cwd() / '.env', project_root / '.env'):
        if candidate.is_file():
            return _parse_env_file(candidate)

    return {}


def _env_get(env_values, key, default=''):
    return os.environ.get(key, env_values.get(key, default))


def get_inventory():
    file_env = _load_env_values()
    merged_env = dict(file_env)
    merged_env.update(os.environ)

    providers = [
        provider.strip()
        for provider in _env_get(file_env, 'OPENCLAW_AGENT1_PROVIDERS', 'SUMOPOD_AI').split(',')
        if provider.strip()
    ] or ['SUMOPOD_AI']

    inventory = {
        'cloud_servers': {
            'hosts': [],
            'vars': {
                'ansible_python_interpreter': '/usr/bin/python3',
                'firewall_trusted_ip': _env_get(file_env, 'FIREWALL_TRUSTED_IP', ''),
                'openclaw_gateway_token': _env_get(file_env, 'OPENCLAW_GATEWAY_TOKEN', ''),
                'openclaw_target_version': _env_get(file_env, 'OPENCLAW_VERSION', 'latest'),
                'sumopod_ai_base_url': _env_get(file_env, 'SUMOPOD_AI_BASE_URL', 'https://ai.sumopod.com/v1'),
                'sumopod_ai_api_key': _env_get(file_env, 'SUMOPOD_AI_API_KEY', ''),
                'ssl_tunnel_local_enabled': _env_get(file_env, 'SSL_TUNNEL_LOCAL_ENABLED', 'true').lower() == 'true',
                'agent1_workspace': _env_get(file_env, 'OPENCLAW_AGENT1_WORKSPACE', 'workspace'),
                'agent1_user_profile': _env_get(file_env, 'OPENCLAW_AGENT1_USER_PROFILE', ''),
                'agent1_identity_profile': _env_get(file_env, 'OPENCLAW_AGENT1_IDENTITY_PROFILE', ''),
                'agent1_agents_profile': _env_get(file_env, 'OPENCLAW_AGENT1_AGENTS_PROFILE', ''),
                'agent1_heartbeat_profile': _env_get(file_env, 'OPENCLAW_AGENT1_HEARTBEAT_PROFILE', ''),
                'agent1_soul_profile': _env_get(file_env, 'OPENCLAW_AGENT1_SOUL_PROFILE', ''),
                'agent1_tools_profile': _env_get(file_env, 'OPENCLAW_AGENT1_TOOLS_PROFILE', ''),
                'agent1_providers': providers,
                'openclaw_git_enabled': _env_get(file_env, 'OPENCLAW_GIT_ENABLED', 'false').lower() == 'true',
                'git_user_name': _env_get(file_env, 'GIT_USER_NAME', 'OpenClaw Assistant'),
                'git_user_email': _env_get(file_env, 'GIT_USER_EMAIL', 'assistant@openclaw.local'),
                'git_remote_url': _env_get(file_env, 'GIT_REMOTE_URL', ''),
                'git_access_token': _env_get(file_env, 'GIT_ACCESS_TOKEN', ''),
                'openclaw_git_sync_period': _env_get(file_env, 'OPENCLAW_GIT_SYNC_PERIOD', '10'),
                'openclaw_force_config': _env_get(file_env, 'OPENCLAW_FORCE_CONFIG', 'false').lower() == 'true',
                'openclaw_force_profiles': _env_get(file_env, 'OPENCLAW_FORCE_PROFILES', 'false').lower() == 'true'
            }
        },
        '_meta': {
            'hostvars': {}
        }
    }

    for env_var, ip in merged_env.items():
        match = SERVER_IP_PATTERN.match(env_var)
        if not (match and ip):
            continue

        suffix = match.group(1)
        index = suffix if suffix else '1'
        hostname = f'server_{index}'

        user_var = f"SERVER_USERNAME{'_' + suffix if suffix else ''}"
        pass_var = f"SERVER_PASSWORD{'_' + suffix if suffix else ''}"
        name_var = f"SERVER_HOSTNAME{'_' + suffix if suffix else ''}"

        user = merged_env.get(user_var) or merged_env.get('SERVER_USERNAME', 'root')
        password = merged_env.get(pass_var) or merged_env.get('SERVER_PASSWORD', '')
        custom_hostname = merged_env.get(name_var)

        inventory['cloud_servers']['hosts'].append(hostname)
        inventory['_meta']['hostvars'][hostname] = {
            'ansible_host': ip,
            'ansible_user': user,
            'ansible_ssh_pass': password,
            'custom_system_hostname': custom_hostname
        }

    return inventory


if __name__ == "__main__":
    print(json.dumps(get_inventory()))
