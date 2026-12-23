#!/bin/bash
# One-time install on the i5, run by the owner:  sudo bash ~/specexec_access/install.sh
# Undo:                                          sudo bash ~/specexec_access/install.sh --remove
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "run with sudo"; exit 1; }
RULE=/etc/sudoers.d/specexec
if [ "${1:-}" = --remove ]; then
  rm -f "$RULE" /usr/local/sbin/specexec-pointer /usr/local/lib/specexec/run_pointer.sh
  rmdir /usr/local/lib/specexec 2>/dev/null || true
  echo "removed"; exit 0
fi
U=${SUDO_USER:?run through sudo}
[[ "$U" =~ ^[a-z_][a-z0-9_-]*$ ]] && [ "$U" != root ] || { echo "unexpected user $U"; exit 1; }
cd "$(dirname "$0")"
bash -n specexec-pointer; bash -n run_pointer.sh
install -d -o root -g root -m 755 /usr/local/lib/specexec
install -o root -g root -m 755 specexec-pointer /usr/local/sbin/specexec-pointer
install -o root -g root -m 644 run_pointer.sh /usr/local/lib/specexec/run_pointer.sh
T=$(mktemp)
echo "$U ALL=(root) NOPASSWD: /usr/local/sbin/specexec-pointer" > "$T"
visudo -cf "$T" >/dev/null || { echo "sudoers rule rejected; nothing changed there"; rm -f "$T"; exit 1; }
install -o root -g root -m 440 "$T" "$RULE"; rm -f "$T"
echo "installed: $U may run /usr/local/sbin/specexec-pointer without a password, nothing else"
