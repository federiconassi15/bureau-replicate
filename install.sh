#!/usr/bin/env bash
# Cross-platform Unix bootstrap. Review this file before executing it.
set -euo pipefail
case "${1:-auto}" in
  auto) ;;
  linux) [[ $(uname -s) == Linux ]] || { echo 'Use the macOS command on macOS.' >&2; exit 1; };;
  macos) [[ $(uname -s) == Darwin ]] || { echo 'Use the Linux command on Linux/WSL.' >&2; exit 1; };;
  *) echo 'Usage: install.sh [linux|macos]' >&2; exit 2;;
esac
[[ $(id -u) != 0 ]] || { echo 'Run as a normal user, not root.' >&2; exit 1; }
command -v python3 >/dev/null || { echo 'Install Python 3.10+ first (Arch: sudo pacman -S python; macOS: brew install python).' >&2; exit 1; }
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
root=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [[ ! -f "$root/scripts/install.py" || ! -f "$root/bureau.py" ]]; then
  command -v git >/dev/null || { echo 'Install Git first.' >&2; exit 1; }
  stage=$(mktemp -d)
  trap 'rm -rf -- "$stage"' EXIT
  printf '\n[ NEXUS ] Downloading current source...\n'
  git clone --quiet --depth 1 --branch main https://github.com/federiconassi15/bureau-replicate.git "$stage/source"
  root="$stage/source"
fi
python3 "$root/scripts/install.py"
