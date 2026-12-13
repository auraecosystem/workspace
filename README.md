# Neovim Lua Workstation

A modern Lua-based evolution of the supplied Vim and tmux configuration.

## Included

- Comma leader key and familiar Vim navigation
- Four-space indentation, search, spelling, autoread and diff helpers
- C/C++ source/header switching
- Telescope file search, buffers and ripgrep-powered project search
- clangd, Lua, Python, TypeScript and Rust LSP setup
- Completion with nvim-cmp
- Treesitter highlighting
- Git signs and Fugitive
- Neo-tree, Lualine and Gruvbox
- Large-file guard that avoids changing global editor state

## Requirements

- Neovim (recommend a current stable release; Neovim 0.10+)
- Git
- A C compiler and `make` for the optional Telescope native FZF extension
- `ripgrep` (`rg`) for live grep
- Language servers are installed through Mason; C/C++ projects should also have a working `clangd` toolchain.

## Install

Back up any existing configuration first:

```sh
mv ~/.config/nvim ~/.config/nvim.backup
```

Copy this directory's contents into `~/.config/nvim`, preserving the `lua/` folder.

Then launch:

```sh
nvim
```

lazy.nvim bootstraps itself and installs plugins. Run `:checkhealth` after installation.

## Useful keys

| Key | Action |
|---|---|
| `,` | Leader |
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
| `,rn` | Rename symbol (when LSP attached) |
| `,ca` | Code action (when LSP attached) |
| `gd` / `gr` / `K` | Definition / references / hover |

## Notes and deliberate changes

- This is Neovim Lua, not a Vimscript `.vimrc`. It does not load Pathogen, CtrlP, Airline, YouCompleteMe, Conque, Ack.vim, Tagbar or NERDTree.
- Their main workflows are replaced by maintained Neovim-native alternatives.
- The original Python function `JumpToModifiedFileLine()` and custom `BufferList()` were not included because their implementations were not supplied.
- The original large-file behavior made buffers read-only and modified global `eventignore`; this version instead disables swap/undo locally for files above 10 MiB. Review before editing very large files.
- The original insert-mode abbreviations were intentionally omitted: many single-letter abbreviations can unexpectedly rewrite normal code and prose. They should be reintroduced only as explicit snippets.
- The original Solarized theme is replaced by Gruvbox as a self-contained default. To use Solarized instead, add a compatible Solarized plugin and change the colorscheme line in `lua/plugins/ui.lua`.
- The old tmux bracketed-paste escape-sequence injection is not reproduced. Modern terminal emulators and tmux generally handle bracketed paste; avoid duplicating terminal escape handling without testing the terminal stack.
- No credentials, project-specific paths, or machine-specific `/home/...` paths are embedded.

## Validation

Inside Neovim:

```vim
:checkhealth
:Lazy
:Mason
:messages
```

For a Lua syntax check, if `luac` is installed:

```sh
find ~/.config/nvim -name '*.lua' -print0 | xargs -0 -n1 luac -p
```

For project search, install `ripgrep`. For native Telescope FZF acceleration, install a C compiler and `make`.
