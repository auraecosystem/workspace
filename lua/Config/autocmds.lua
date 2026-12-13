local group = vim.api.nvim_create_augroup("UserConfig", { clear = true })

-- Reload buffers changed outside Neovim (e.g. Git tools or difftool).
vim.api.nvim_create_autocmd({ "FocusGained", "BufEnter", "CursorHold" }, {
  group = group,
  pattern = "*",
  command = "checktime",
})

-- Markdown and selected text formats
vim.api.nvim_create_autocmd({ "BufRead", "BufNewFile" }, {
  group = group,
  pattern = { "*.md", "*.markdown", "*.txt" },
  callback = function()
    vim.opt_local.spell = true
  end,
})

vim.api.nvim_create_autocmd({ "BufRead", "BufNewFile" }, {
  group = group,
  pattern = { "*.test", "*.patch", "*.diff" },
  callback = function()
    vim.bo.filetype = "diff"
  end,
})

-- Keep cursor position when reopening files.
vim.api.nvim_create_autocmd("BufReadPost", {
  group = group,
  callback = function()
    local mark = vim.api.nvim_buf_get_mark(0, '"')
    local line_count = vim.api.nvim_buf_line_count(0)
    if mark[1] > 0 and mark[1] <= line_count then
      pcall(vim.api.nvim_win_set_cursor, 0, mark)
    end
  end,
})

-- Highlight trailing whitespace without clobbering other matches.
vim.api.nvim_create_autocmd({ "BufWinEnter", "InsertLeave" }, {
  group = group,
  callback = function()
    vim.fn.matchadd("ExtraWhitespace", [[\s\+$]], 10)
  end,
})
vim.api.nvim_create_autocmd("ColorScheme", {
  group = group,
  callback = function()
    vim.api.nvim_set_hl(0, "ExtraWhitespace", { bg = "#ff0000" })
  end,
})

-- Large files: reduce expensive features locally; do not alter global eventignore.
local large_file_group = vim.api.nvim_create_augroup("LargeFileGuard", { clear = true })
vim.api.nvim_create_autocmd("BufReadPre", {
  group = large_file_group,
  callback = function(args)
    local path = vim.api.nvim_buf_get_name(args.buf)
    local stat = (vim.uv or vim.loop).fs_stat(path)
    if stat and stat.size > 10 * 1024 * 1024 then
      vim.b[args.buf].large_file = true
      vim.bo[args.buf].swapfile = false
      vim.bo[args.buf].undofile = false
      vim.bo[args.buf].syntax = "off"
      vim.schedule(function()
        if vim.api.nvim_buf_is_valid(args.buf) then
          vim.notify("Large file detected (>10 MiB): reduced editing overhead", vim.log.levels.INFO)
        end
      end)
    end
  end,
})
