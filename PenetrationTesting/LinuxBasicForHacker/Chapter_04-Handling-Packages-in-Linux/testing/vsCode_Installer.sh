#!/usr/bin/env bash
# Installs Visual Studio Code on Kali and other Debian-based systems.
# Steps follow https://code.visualstudio.com/docs/setup/linux
set -euo pipefail

KEY=/usr/share/keyrings/microsoft.gpg
SOURCE=/etc/apt/sources.list.d/vscode.sources
OLD_SOURCE=/etc/apt/sources.list.d/vscode.list
OLD_KEY=/etc/apt/trusted.gpg.d/packages.microsoft.gpg

if [[ $EUID -ne 0 ]]; then
    echo "Run this script with sudo." >&2
    exit 1
fi

tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

echo "1/4 Installing requirements..."
apt-get update
apt-get install -y wget gpg

echo "2/4 Saving Microsoft's signing key..."
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > "$tmp"
install -o root -g root -m 644 "$tmp" "$KEY"

echo "3/4 Adding the VS Code repository..."
# Remove what the older version of this script added, so the two don't conflict.
rm -f "$OLD_SOURCE" "$OLD_KEY"
cat > "$SOURCE" <<EOF
Types: deb
URIs: https://packages.microsoft.com/repos/code
Suites: stable
Components: main
Architectures: amd64,arm64
Signed-By: $KEY
EOF

echo "4/4 Installing VS Code..."
apt-get update
apt-get install -y code

echo "Done. Open VS Code from the menu, or run: code"
