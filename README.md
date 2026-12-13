# Aura Terminal Workstation

A portable, unified terminal development environment combining this repository's Neovim Lua configuration with tmux.

## Repository layout

- Repository root: Neovim configuration (`init.lua`, `lua/`, and this documentation).
- `tmux/tmux.conf`: modern tmux configuration with Vim-style navigation.
- `scripts/install.sh`: backup-first symlink installer.

The existing Neovim configuration remains at the repository root; it is not duplicated into a nested `nvim/` directory.

## Requirements

- Git
- Neovim 0.10+ (0.11+ recommended)
- tmux 3.2+ (3.3+ recommended)
- A terminal with 256-color support; true color is preferred
- `ripgrep` for Telescope live grep
- `make` and a C compiler for Telescope's optional native FZF extension

Language servers (clangd, lua-language-server, pyright, typescript-language-server, rust-analyzer) can be installed through Mason in Neovim. Some language servers also require their language runtime/toolchain separately.

## Install

From a clone of this repository:

```sh
chmod +x scripts/install.sh
./scripts/install.sh
```

The installer links the repository root to `$XDG_CONFIG_HOME/nvim` (or `~/.config/nvim`) and links the tmux configuration to `$XDG_CONFIG_HOME/tmux/tmux.conf`. Existing files, directories, and symlinks at those destinations are moved to timestamped `.backup-YYYYMMDD-HHMMSS` paths before links are created. If a backup path already exists, installation stops rather than overwriting it.

The installer does not install system packages, use elevated privileges, or modify shell startup files. To undo the links, remove the two symlinks and restore the corresponding backup paths if needed.

Launch:

```sh
nvim
tmux
```

Neovim bootstraps lazy.nvim on first launch. Inside Neovim, run `:checkhealth`, `:Lazy`, and `:Mason` to inspect setup.

## tmux key bindings

The prefix is `Alt-x` (Meta-x), preserving the historical configuration. Some terminal and mobile keyboard combinations cannot reliably send Meta-x. If yours cannot, edit `tmux/tmux.conf` and replace `M-x` with `C-a`.

After changing the config, reload from inside tmux with the prefix then `r`.

| Binding after prefix | Action |
|---|---|
| `c` | New window in current directory |
| `|` | Split left/right |
| `-` | Split top/bottom |
| `h j k l` | Move between panes |
| `H J K L` | Resize pane |
| `Ctrl-h` / `Ctrl-l` | Previous / next window |
| `[` then `v` | Begin selection in copy mode |
| `y` | Copy selection and exit copy mode |
| `p` | Paste buffer |
| `P` | Toggle pane logging |
| `r` | Reload tmux config |

## Neovim key bindings

Leader is comma.

| Binding | Action |
|---|---|
| `,ff` / `Ctrl-p` | Find files |
| `,fg` | Live grep |
| `,fa` | Search word under cursor |
| `,fb` | Find buffers |
| `,N` | Toggle file explorer |
| `,t` | Switch C/C++ source/header |
| `,gs` | Git status |
| `,gd` | Git diff |
| `,1` through `,4` | Get diff from selected diff window |
| `Ctrl-h` / `Ctrl-l` | Previous / next buffer |
| `Ctrl-j` / `Ctrl-k` | Next / previous quickfix item |
| `,W` | Toggle wrap |
| `,L` | Toggle list characters |
| `,ss` | Toggle spell checking |
| `,Space` | Clear search highlight |
| `,rn` / `,ca` | LSP rename / code action |
| `gd` / `gr` / `K` | LSP definition / references / hover |

## Compatibility and safety

- This is a portable configuration, not a Nix flake. NixOS packaging can be added separately once the target NixOS generation and package policy are chosen.
- Deprecated tmux options such as `status-utf8`, `status-fg`, and `pane-border-fg` have been replaced with modern options.
- Legacy Vim Python 2 hooks, Conque GDB, custom functions whose implementations were not supplied, and potentially unsafe single-character insert abbreviations are not carried forward.
- The tmux `M-x` prefix depends on terminal key reporting; use `C-a` if Alt-x is intercepted.
- Plugin bootstrap and language-server installation require network access.
- No credentials or machine-specific absolute paths are embedded.

## Validation

Run these checks after installing dependencies:

```sh
sh -n scripts/install.sh
tmux -V
tmux -f "$HOME/.config/tmux/tmux.conf" -L aura-check new-session -d
tmux -L aura-check kill-server
nvim --headless '+checkhealth' +qa
```

For Lua syntax validation (requires `luac`):

```sh
find . -name '*.lua' -print0 | xargs -0 -n1 luac -p
```

These commands are validation instructions; a successful repository update does not imply they have been run on every target machine.
