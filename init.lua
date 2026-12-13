-- Neovim Lua workstation configuration
-- Entry point: ~/.config/nvim/init.lua

-- Keep module names aligned with the repository's case-sensitive paths.
require("Config.options")
require("Config.keymaps")
require("Config.autocmds")
require("Config.lazy")
