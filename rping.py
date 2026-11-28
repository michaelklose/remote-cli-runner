#!/usr/bin/env python3
import os
import sys
import subprocess
import configparser
import socket
from pathlib import Path

# Default location: ~/.remote-cli-runner.ini
CONFIG_PATH = Path.home() / ".remote-cli-runner.ini"


def load_config():
    if not CONFIG_PATH.exists():
        print(f"Config file not found: {CONFIG_PATH}", file=sys.stderr)
        print("Create it with a [remote] section (host, user, key, port).", file=sys.stderr)
        sys.exit(1)

    config = configparser.ConfigParser()
    config.read(CONFIG_PATH)

    if "remote" not in config:
        print(f"[remote] section missing in {CONFIG_PATH}", file=sys.stderr)
        sys.exit(1)

    remote = config["remote"]
    host = remote.get("host")
    user = remote.get("user")
    key = remote.get("key")
    port = remote.get("port", fallback="22")

    missing = [name for name, value in [("host", host), ("user", user), ("key", key)] if not value]
    if missing:
        print(f"Missing values in [remote] section: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    return host, user, key, port


def resolve_ip(host):
    try:
        return socket.gethostbyname(host)
    except Exception:
        return "unknown"


def main():
    if len(sys.argv) < 2:
        print("Usage: rping <ping-arguments...>", file=sys.stderr)
        print("Example: rping 8.8.8.8 -c 4", file=sys.stderr)
        sys.exit(1)

    ping_args = sys.argv[1:]
    host, user, key, port = load_config()
    resolved_ip = resolve_ip(host)

    # Print banner
    print(f"Running ping on host {host} with IP {resolved_ip}")

    # Build actual SSH command
    ssh_cmd = [
        "ssh",
        "-i", key,
        "-p", str(port),
        f"{user}@{host}",
        "ping",
        *ping_args,
    ]

    try:
        result = subprocess.run(ssh_cmd)
        sys.exit(result.returncode)

    except FileNotFoundError:
        print("Error: ssh client not found. Install OpenSSH client and ensure 'ssh' is in PATH.", file=sys.stderr)
        sys.exit(1)

    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
