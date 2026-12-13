-- EnglishScript workspace integration and RODA project context.
-- This is a local developer workflow; it does not connect to a RODA model API.

local source = debug.getinfo(1, "S").source:sub(2)
local workspace_root = vim.fn.fnamemodify(source, ":p:h:h:h")
local project_root = workspace_root .. "/projects/englishscript"
local agent_contract = workspace_root .. "/.roda/agents/englishscript.md"

local function project_available()
  if vim.fn.isdirectory(project_root) ~= 1 then
    vim.notify(
      "EnglishScript submodule is missing. Run: git submodule update --init --recursive",
      vim.log.levels.WARN
    )
    return false
  end
  return true
end

local function open_project_file(relative_path)
  if not project_available() then
    return
  end
  local path = project_root .. "/" .. relative_path
  if vim.fn.filereadable(path) ~= 1 then
    vim.notify("EnglishScript file not found: " .. path, vim.log.levels.WARN)
    return
  end
  vim.cmd.edit(vim.fn.fnameescape(path))
end

local function run_make(target)
  if not project_available() then
    return
  end
  if vim.fn.executable("make") ~= 1 then
    vim.notify("GNU Make is required for EnglishScript build tasks.", vim.log.levels.ERROR)
    return
  end

  vim.cmd("botright 14new")
  vim.fn.termopen({ "make", target }, {
    cwd = project_root,
    on_exit = function(_, code)
      vim.schedule(function()
        local level = code == 0 and vim.log.levels.INFO or vim.log.levels.ERROR
        vim.notify("EnglishScript make " .. target .. " exited with code " .. code, level)
      end)
    end,
  })
  vim.cmd("startinsert")
end

vim.api.nvim_create_user_command("EnglishScript", function()
  if not project_available() then
    return
  end
  local ok, telescope = pcall(require, "telescope.builtin")
  if ok then
    telescope.find_files({ cwd = project_root, prompt_title = "EnglishScript" })
  else
    vim.notify("Telescope is unavailable; use :EnglishScriptReadme or open the project path.", vim.log.levels.WARN)
  end
end, { desc = "Browse the EnglishScript submodule" })

vim.api.nvim_create_user_command("EnglishScriptReadme", function()
  open_project_file("README.md")
end, { desc = "Open EnglishScript README" })

vim.api.nvim_create_user_command("EnglishScriptArchitecture", function()
  open_project_file("docs/architecture.md")
end, { desc = "Open EnglishScript architecture documentation" })

vim.api.nvim_create_user_command("EnglishScriptAudit", function()
  open_project_file("docs/audit.md")
end, { desc = "Open EnglishScript audit report" })

vim.api.nvim_create_user_command("EnglishScriptBuild", function()
  run_make("all")
end, { desc = "Build EnglishScript and Alvin (requires the external ES SDK)" })

vim.api.nvim_create_user_command("EnglishScriptTest", function()
  run_make("test")
end, { desc = "Run EnglishScript and Alvin tests (requires the external ES SDK)" })

vim.api.nvim_create_user_command("RodaEnglishScript", function()
  if vim.fn.filereadable(agent_contract) ~= 1 then
    vim.notify("RODA EnglishScript agent contract is missing.", vim.log.levels.ERROR)
    return
  end
  vim.cmd.edit(vim.fn.fnameescape(agent_contract))
end, { desc = "Open RODA AI's EnglishScript project instructions" })

vim.api.nvim_create_user_command("EnglishScriptStatus", function()
  local result = vim.system({
    "git", "-C", workspace_root, "submodule", "status", "--", "projects/englishscript",
  }, { text = true }):wait()
  local output = (result.stdout or "") .. (result.stderr or "")
  if result.code == 0 then
    vim.notify(vim.trim(output), vim.log.levels.INFO)
  else
    vim.notify(vim.trim(output), vim.log.levels.ERROR)
  end
end, { desc = "Show the pinned EnglishScript submodule revision" })
