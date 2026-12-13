# Aura Terminal Workstation

A portable, unified terminal development environment combining this repository's Neovim Lua configuration with tmux.

## Repository layout

- Repository root: Neovim configuration (`init.lua`, `lua/`, and this documentation).
- `tmux/tmux.conf`: modern tmux configuration with Vim-style navigation.
- `scripts/install.sh`: backup-first symlink installer.
- `projects/englishscript`: EnglishScript and Alvin AI, tracked as a Git submodule.
- `.roda/agents/englishscript.md`: RODA AI's independent project-agent contract for EnglishScript.

The existing Neovim configuration remains at the repository root; it is not duplicated into a nested `nvim/` directory. Module loading respects the repository's case-sensitive `lua/Config` and `lua/Plug-ins` paths.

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
git clone --recurse-submodules https://github.com/auraecosystem/workspace.git
cd workspace
chmod +x scripts/install.sh
./scripts/install.sh
```

If the repository was cloned without submodules, initialize the project mirror with:

```sh
git submodule update --init --recursive
```

The installer links the repository root to `$XDG_CONFIG_HOME/nvim` (or `~/.config/nvim`) and links the tmux configuration to `$XDG_CONFIG_HOME/tmux/tmux.conf`. Existing files, directories, and symlinks at those destinations are moved to timestamped `.backup-YYYYMMDD-HHMMSS` paths before links are created. If a backup path already exists, installation stops rather than overwriting it.

The installer does not install system packages, use elevated privileges, or modify shell startup files. To undo the links, remove the two symlinks and restore the corresponding backup paths if needed.

Launch:

```sh
nvim
tmux
```

Neovim bootstraps lazy.nvim on first launch. Inside Neovim, run `:checkhealth`, `:Lazy`, and `:Mason` to inspect setup.

## EnglishScript + RODA AI integration

The full EnglishScript/Alvin AI repository is linked at `projects/englishscript` from `auraecosystem/Es`, tracking its `draft` branch at a reviewed, pinned commit. The upstream repository remains authoritative; this workspace stores only the submodule reference and workspace-specific integration material.

RODA AI is designated as the independent workspace-level engineering agent for EnglishScript. It is separate from Alvin AI. The agent contract is documented in `.roda/agents/englishscript.md`; this configuration does not claim that a RODA model runtime or API is already connected.

The Neovim integration adds these commands:

| Command | Action |
|---|---|
| `:EnglishScript` | Browse the submodule with Telescope |
| `:EnglishScriptReadme` | Open upstream README |
| `:EnglishScriptArchitecture` | Open architecture documentation |
| `:EnglishScriptAudit` | Open upstream audit |
| `:EnglishScriptBuild` | Run `make all` in the submodule |
| `:EnglishScriptTest` | Run `make test` in the submodule |
| `:EnglishScriptStatus` | Show the pinned submodule revision |
| `:RodaEnglishScript` | Open RODA's project-agent contract |

Build and test commands require the external EnglishScript SDK, runtime libraries, and data dependencies described in the upstream developer guide. They report actual command exit status; they do not imply that unavailable dependencies are installed.

See [projects/README.md](projects/README.md) for submodule operations and command details, and [the RODA agent contract](.roda/agents/englishscript.md) for responsibilities and validation boundaries.

## RODA local agent runtime

RODA now has a dependency-free Python CLI that connects to a local OpenAI-compatible model server. Configure `RODA_BASE_URL` and the installed `RODA_MODEL`, then run:

```sh
python3 -m roda doctor
python3 -m roda chat
```

Inside Neovim, use `:RodaDoctor` or `:RodaChat`. RODA can inspect workspace files, read Git status, and run a fixed allowlist of validation checks. It cannot write files, execute arbitrary shell commands, install software, or push/merge code. No model weights or inference server are bundled; a local backend must be installed and started separately. See [RODA runtime documentation](docs/roda-runtime.md).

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
python scripts/check-workspace.py
tmux -V
tmux -f "$HOME/.config/tmux/tmux.conf" -L aura-check new-session -d
tmux -L aura-check kill-server
nvim --headless '+checkhealth' +qa
```

For Lua syntax validation (requires `luac`):

```sh
find init.lua lua -type f -name '*.lua' -print0 | xargs -0 -r -n1 luac -p
```

GitHub Actions runs structural, shell, Lua syntax, and tmux configuration checks. These do not build Alvin; the native EnglishScript SDK/runtime tests remain a separate validation step.