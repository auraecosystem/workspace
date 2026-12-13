-- EnglishScript workspace integration and RODA local agent commands.
local source = debug.getinfo(1, "S").source:sub(2)
local workspace_root = vim.fn.fnamemodify(source, ":p:h:h:h")
local project_root = workspace_root .. "/projects/englishscript"
local agent_contract = workspace_root .. "/.roda/agents/englishscript.md"

local function project_available()
  if vim.fn.isdirectory(project_root) ~= 1 then
    vim.notify("EnglishScript submodule is missing. Run: git submodule update --init --recursive", vim.log.levels.WARN)
    return false
  end
  return true
end

local function open_project_file(relative_path)
  if not project_available() then return end
  local path = project_root .. "/" .. relative_path
  if vim.fn.filereadable(path) ~= 1 then
    vim.notify("EnglishScript file not found: " .. path, vim.log.levels.WARN)
    return
  end
  vim.cmd.edit(vim.fn.fnameescape(path))
end

local function run_make(target)
  if not project_available() then return end
  if vim.fn.executable("make") ~= 1 then
    vim.notify("GNU Make is required for EnglishScript build tasks.", vim.log.levels.ERROR)
    return
  end
  vim.cmd("botright 14new")
  vim.fn.termopen({ "make", target }, {
    cwd = project_root,
    on_exit = function(_, code)
      vim.schedule(function()
        vim.notify("EnglishScript make " .. target .. " exited with code " .. code, code == 0 and vim.log.levels.INFO or vim.log.levels.ERROR)
      end)
    end,
  })
  vim.cmd("startinsert")
end

local function run_roda(command)
  if vim.fn.executable("python3") ~= 1 then
    vim.notify("Python 3 is required for the RODA local agent.", vim.log.levels.ERROR)
    return
  end
  vim.cmd("botright 16new")
  vim.fn.termopen({ "python3", "-m", "roda", command }, { cwd = workspace_root })
  vim.cmd("startinsert")
end

vim.api.nvim_create_user_command("EnglishScript", function()
  if not project_available() then return end
  local ok, telescope = pcall(require, "telescope.builtin")
  if ok then telescope.find_files({ cwd = project_root, prompt_title = "EnglishScript" })
  else vim.notify("Telescope is unavailable; open the project path directly.", vim.log.levels.WARN) end
end, { desc = "Browse the EnglishScript submodule" })
vim.api.nvim_create_user_command("EnglishScriptReadme", function() open_project_file("README.md") end, { desc = "Open upstream README" })
vim.api.nvim_create_user_command("EnglishScriptArchitecture", function() open_project_file("docs/architecture.md") end, { desc = "Open upstream architecture" })
vim.api.nvim_create_user_command("EnglishScriptAudit", function() open_project_file("docs/audit.md") end, { desc = "Open upstream audit" })
vim.api.nvim_create_user_command("EnglishScriptBuild", function() run_make("all") end, { desc = "Build EnglishScript and Alvin" })
vim.api.nvim_create_user_command("EnglishScriptTest", function() run_make("test") end, { desc = "Run EnglishScript and Alvin tests" })
vim.api.nvim_create_user_command("RodaEnglishScript", function()
  if vim.fn.filereadable(agent_contract) ~= 1 then vim.notify("RODA project contract is missing.", vim.log.levels.ERROR); return end
  vim.cmd.edit(vim.fn.fnameescape(agent_contract))
end, { desc = "Open RODA's EnglishScript project instructions" })
vim.api.nvim_create_user_command("EnglishScriptStatus", function()
  local result = vim.system({ "git", "-C", workspace_root, "submodule", "status", "--", "projects/englishscript" }, { text = true }):wait()
  vim.notify(vim.trim((result.stdout or "") .. (result.stderr or "")), result.code == 0 and vim.log.levels.INFO or vim.log.levels.ERROR)
end, { desc = "Show pinned EnglishScript revision" })
vim.api.nvim_create_user_command("RodaChat", function() run_roda("chat") end, { desc = "Start RODA local AI chat" })
vim.api.nvim_create_user_command("RodaDoctor", function() run_roda("doctor") end, { desc = "Check RODA backend configuration" })
