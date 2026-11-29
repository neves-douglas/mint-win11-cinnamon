#!/usr/bin/env bash
# Roda como root via pkexec — uma senha só.
#   root-helper.sh setup [--brave-repo] [--cursor-repo] [--apt pkg ...] [--deb file ...]
#   root-helper.sh antigravity /tmp/arquivo.tar.gz
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

action="${1:-}"
shift || true

setup() {
  local brave=0 cursor=0
  local apt_pkgs=()
  local debs=()
  local mode=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --brave-repo) brave=1; mode="" ;;
      --cursor-repo) cursor=1; mode="" ;;
      --apt) mode=apt ;;
      --deb) mode=deb ;;
      *)
        if [[ "$mode" == apt ]]; then
          apt_pkgs+=("$1")
        elif [[ "$mode" == deb ]]; then
          debs+=("$1")
        else
          echo "argumento fora de lugar: $1" >&2
          exit 1
        fi
        ;;
    esac
    shift
  done

  if [[ "$brave" -eq 1 ]]; then
    install -d /usr/share/keyrings
    curl -fsSLo /usr/share/keyrings/brave-browser-archive-keyring.gpg \
      https://brave-browser-apt-release.s3.brave.com/brave-browser-archive-keyring.gpg
    cat >/etc/apt/sources.list.d/brave-browser-release.sources <<'EOF'
Types: deb
URIs: https://brave-browser-apt-release.s3.brave.com
Suites: stable
Components: main
Architectures: amd64 arm64
Signed-By: /usr/share/keyrings/brave-browser-archive-keyring.gpg
EOF
  fi

  if [[ "$cursor" -eq 1 ]]; then
    install -d /usr/share/keyrings
    curl -fsSL https://downloads.cursor.com/keys/anysphere.asc \
      | gpg --dearmor -o /usr/share/keyrings/anysphere.gpg
    cat >/etc/apt/sources.list.d/cursor.sources <<'EOF'
Types: deb
URIs: https://downloads.cursor.com/aptrepo
Suites: stable
Components: main
Architectures: amd64 arm64
Signed-By: /usr/share/keyrings/anysphere.gpg
EOF
  fi

  apt-get update -y

  if [[ ${#apt_pkgs[@]} -gt 0 ]]; then
    apt-get install -y "${apt_pkgs[@]}"
  fi
  if [[ ${#debs[@]} -gt 0 ]]; then
    apt-get install -y "${debs[@]}"
  fi
}

case "$action" in
  setup) setup "$@" ;;
  apt)
    apt-get update -y
    apt-get install -y "$@"
    ;;
  antigravity)
    archive="$1"
    mkdir -p /opt/antigravity-ide
    tar -xzf "$archive" -C /opt/antigravity-ide --strip-components=1 || \
      tar -xzf "$archive" -C /opt/antigravity-ide
    find /opt/antigravity-ide -maxdepth 3 -type f -name 'antigravity-ide' -exec chmod +x {} \;
    ;;
  *)
    echo "ação desconhecida: $action" >&2
    exit 1
    ;;
esac
