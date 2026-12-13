return {
  {
    "nvim-telescope/telescope.nvim",
    dependencies = {
      "nvim-lua/plenary.nvim",
      { "nvim-telescope/telescope-fzf-native.nvim", build = "make" },
    },
    opts = {
      defaults = {
        prompt_prefix = "   ",
        selection_caret = "➜ ",
        path_display = { "smart" },
        file_ignore_patterns = {
          "node_modules", ".git/", "build/", "dist/", "bin/", "lib/",
        },
      },
      extensions = { fzf = {} },
    },
    config = function(_, opts)
      local telescope = require("telescope")
      telescope.setup(opts)
      pcall(telescope.load_extension, "fzf")
    end,
  },
}
