#!/usr/bin/env sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
CONFIG_HOME=${XDG_CONFIG_HOME:-"$HOME/.config"}
STAMP=$(date +%Y%m%d-%H%M%S)

backup_and_link() {
  source_path=$1
  target_path=$2
  backup_path="$target_path.backup-$STAMP"
  mkdir -p "$(dirname "$target_path")"

  # Preserve files, directories, and symlinks rather than deleting user data.
  if [ -e "$target_path" ] || [ -L "$target_path" ]; then
    if [ -e "$backup_path" ] || [ -L "$backup_path" ]; then
      printf 'Refusing to overwrite existing backup: %s\n' "$backup_path" >&2
      exit 1
    fi
    mv "$target_path" "$backup_path"
    printf 'Backed up %s -> %s\n' "$target_path" "$backup_path"
  fi

  ln -s "$source_path" "$target_path"
  printf 'Linked %s -> %s\n' "$target_path" "$source_path"
}

# The repository root is the Neovim config: init.lua and lua/ live here.
backup_and_link "$ROOT" "$CONFIG_HOME/nvim"
backup_and_link "$ROOT/tmux/tmux.conf" "$CONFIG_HOME/tmux/tmux.conf"

printf '\nAura Terminal Workstation installed.\n'
printf 'Launch with: nvim   and   tmux\n'
printf 'Neovim bootstraps lazy.nvim on first launch (Git/network required).\n'
printf 'No system packages or shell startup files were changed.\n'
