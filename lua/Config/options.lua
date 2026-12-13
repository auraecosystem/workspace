local opt = vim.opt
local g = vim.g

-- General
vim.cmd("filetype plugin indent on")
vim.cmd("syntax enable")
opt.compatible = false
opt.modelines = 0
opt.encoding = "utf-8"
opt.hidden = true
opt.updatetime = 300
opt.timeoutlen = 500
opt.ttimeoutlen = 10
opt.backspace = { "indent", "eol", "start" }
opt.completeopt = { "menu", "menuone", "noselect" }
opt.mouse = "a"
opt.clipboard = "unnamedplus"
opt.path:append("**")
opt.wildmenu = true
opt.wildmode = { "list:longest", "full" }

-- Indentation (preserves the original four-space preference)
opt.tabstop = 4
opt.softtabstop = 4
opt.shiftwidth = 4
opt.expandtab = true
opt.autoindent = true
opt.smartindent = true

-- Display
opt.number = true
opt.relativenumber = false
opt.cursorline = true
opt.ruler = true
opt.showmode = true
opt.showcmd = true
opt.laststatus = 3
opt.scrolloff = 3
opt.signcolumn = "yes"
opt.wrap = false
opt.textwidth = 159
opt.colorcolumn = "160"
opt.virtualedit = "all"

-- Search
opt.ignorecase = true
opt.smartcase = true
opt.incsearch = true
opt.hlsearch = true
opt.showmatch = true

-- Files, undo, backups
opt.swapfile = true
opt.backup = false
opt.writebackup = false
opt.undofile = true
opt.undolevels = 10000
opt.confirm = true

-- Splits
opt.splitright = true
opt.splitbelow = true

-- Diff / completion / spelling
opt.diffopt:append({ "vertical", "iwhite", "filler" })
opt.spelllang = { "en_gb" }
opt.complete:append("kspell")

-- Terminal colors; use terminal's true-color support when available.
opt.termguicolors = true
opt.background = "dark"

-- Keep a generous but bounded history.
opt.history = 10000

-- Ignore generated/vendor directories in file and command completion.
opt.wildignore:append({
  "*/bin/*", "*/lib/*", "*/build/*", "*/dist/*",
  "*/node_modules/*", "*/.git/*", "*/.svn/*",
  "*.so", "*.swp", "*.zip", "*.o", "*.a"
})

-- Leader key
g.mapleader = ","
g.maplocalleader = ","
