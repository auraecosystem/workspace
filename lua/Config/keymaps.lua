local map = vim.keymap.set
local opts = { noremap = true, silent = true }

-- Save and clear search
map({ "n", "i", "v" }, "<C-s>", function()
  if vim.fn.mode() == "i" then
    return "<C-o>:update<CR>"
  end
  return "<Cmd>update<CR>"
end, { expr = true, silent = true, desc = "Save file" })
map("n", "<leader><Space>", "<Cmd>nohlsearch<CR>", opts)
map("n", "*", "*``", { desc = "Search word without moving cursor" })

-- Buffers
map("n", "<C-h>", "<Cmd>bprevious<CR>", opts)
map("n", "<C-l>", "<Cmd>bnext<CR>", opts)
map("n", "<leader>bd", "<Cmd>bdelete<CR>", { desc = "Delete buffer" })
map("n", "<leader>bD", "<Cmd>bdelete!<CR>", { desc = "Force delete buffer" })

-- Window navigation and splits
map("n", "<leader>w", "<Cmd>vsplit<CR><C-w>l", { desc = "Vertical split" })
map("n", "<leader>s", "<Cmd>split<CR>", { desc = "Horizontal split" })
map("n", "<C-w>h", "<C-w>h", opts)
map("n", "<C-w>j", "<C-w>j", opts)
map("n", "<C-w>k", "<C-w>k", opts)
map("n", "<C-w>l", "<C-w>l", opts)

-- Quickfix navigation
map("n", "<C-j>", "<Cmd>cnext<CR>zz", { desc = "Next quickfix item" })
map("n", "<C-k>", "<Cmd>cprev<CR>zz", { desc = "Previous quickfix item" })
map("n", "<leader>co", "<Cmd>copen<CR>", { desc = "Open quickfix" })
map("n", "<leader>cc", "<Cmd>cclose<CR>", { desc = "Close quickfix" })

-- Wrap, list chars, virtual editing
map("n", "<leader>W", "<Cmd>set wrap!<CR>", { desc = "Toggle wrap" })
map("n", "<leader>L", "<Cmd>set list!<CR>", { desc = "Toggle list chars" })
map("n", "<leader>V", "<Cmd>set virtualedit=all<CR>", { desc = "Virtual edit on" })
map("n", "<leader>v", "<Cmd>set virtualedit=<CR>", { desc = "Virtual edit off" })

-- Move between source/header files (C/C++)
map("n", "<leader>t", function()
  local ext = vim.fn.expand("%:e")
  local stem = vim.fn.expand("%:t:r")
  local candidates
  if ext == "cpp" or ext == "cc" or ext == "cxx" then
    candidates = { stem .. ".h", stem .. ".hpp", stem .. ".hh" }
  else
    candidates = { stem .. ".cpp", stem .. ".cc", stem .. ".cxx" }
  end
  for _, name in ipairs(candidates) do
    local found = vim.fn.findfile(name, vim.o.path)
    if found ~= "" then
      vim.cmd.edit(vim.fn.fnameescape(found))
      return
    end
  end
  vim.notify("No matching source/header file found", vim.log.levels.WARN)
end, { desc = "Switch source/header" })

-- Vimdiff conflict helpers: select a diff window, then choose its change.
for i = 1, 4 do
  map("n", "<leader>" .. i, function()
    vim.cmd("diffget " .. i)
    vim.cmd("diffupdate")
  end, { desc = "Get diff from window " .. i })
end

-- Marks retained from the original workflow
map("n", "<leader>m", "mM", { desc = "Set working mark" })
map("n", "<leader>n", "'Mzz", { desc = "Return to working mark" })

-- Toggle spell checking
map("n", "<leader>ss", "<Cmd>setlocal spell!<CR>", { desc = "Toggle spell check" })

-- Insert mode escape shortcut
map("i", "jk", "<Esc>", { desc = "Leave insert mode" })

-- Search current word with Telescope (configured in plugin file)
map("n", "<leader>fa", function()
  require("telescope.builtin").grep_string({ search = vim.fn.expand("<cword>") })
end, { desc = "Search project for word" })
map("n", "<leader>ff", function()
  require("telescope.builtin").find_files()
end, { desc = "Find files" })
map("n", "<C-p>", function()
  require("telescope.builtin").find_files()
end, { desc = "Find files" })
map("n", "<leader>fg", function()
  require("telescope.builtin").live_grep()
end, { desc = "Live grep" })
map("n", "<leader>fb", function()
  require("telescope.builtin").buffers()
end, { desc = "Find buffers" })
map("n", "<leader>fh", function()
  require("telescope.builtin").help_tags()
end, { desc = "Help tags" })

-- File explorer
map("n", "<leader>N", "<Cmd>Neotree toggle<CR>", { desc = "Toggle file explorer" })

-- Git
map("n", "<leader>gs", "<Cmd>Git<CR>", { desc = "Git status" })
map("n", "<leader>gd", "<Cmd>Gdiffsplit<CR>", { desc = "Git diff" })
map("n", "<leader>gb", "<Cmd>Git blame<CR>", { desc = "Git blame" })

-- Diagnostics / LSP
map("n", "[d", vim.diagnostic.goto_prev, { desc = "Previous diagnostic" })
map("n", "]d", vim.diagnostic.goto_next, { desc = "Next diagnostic" })
map("n", "<leader>e", vim.diagnostic.open_float, { desc = "Show diagnostic" })
map("n", "<leader>q", vim.diagnostic.setloclist, { desc = "Diagnostics to location list" })
