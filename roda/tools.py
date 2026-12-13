"""Small, read-only tool surface exposed to the local RODA model."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 64 * 1024
BLOCKED_NAMES = {
    ".env", ".env.local", ".env.production", ".netrc", ".npmrc", ".pypirc",
    "id_rsa", "id_ed25519", "authorized_keys", "credentials",
}
BLOCKED_DIRS = {".ssh", ".aws", ".gnupg", ".kube", ".azure", ".docker"}


TOOL_SPECS = [
    {"type": "function", "function": {"name": "workspace_list_files", "description": "List visible workspace files under a relative directory.", "parameters": {"type": "object", "properties": {"path": {"type": "string", "default": "."}}, "required": []}}},
    {"type": "function", "function": {"name": "workspace_read_file", "description": "Read a UTF-8, non-secret text file inside the workspace (maximum 64 KiB).", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "workspace_git_status", "description": "Read git status for the workspace.", "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {"name": "workspace_run_check", "description": "Request a human-approved predefined validation check. The user must explicitly approve each run. Supported IDs: structure, python-tests, shell-syntax, lua-syntax, tmux-config.", "parameters": {"type": "object", "properties": {"check": {"type": "string", "enum": ["structure", "python-tests", "shell-syntax", "lua-syntax", "tmux-config"]}}, "required": ["check"]}}},
]


def _inside_workspace(relative: str) -> Path:
    candidate = (ROOT / relative).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValueError("Path escapes the workspace root.") from exc
    parts = {part.lower() for part in candidate.parts}
    if ".git" in parts:
        raise ValueError("Access to Git internals is not permitted.")
    if parts & BLOCKED_DIRS or any(
        part in BLOCKED_NAMES or part.startswith(".env") or "secret" in part or "credential" in part
        or part.endswith((".pem", ".key"))
        for part in parts
    ):
        raise ValueError("Access to credential or secret files is not permitted.")
    return candidate


def list_files(path: str = ".") -> str:
    directory = _inside_workspace(path)
    if not directory.is_dir():
        raise ValueError(f"Not a directory: {path}")
    rows = []
    for item in sorted(directory.iterdir(), key=lambda p: p.name.lower()):
        if item.name.startswith(".") or item.name == ".git":
            continue
        rows.append(item.name + ("/" if item.is_dir() else ""))
    return "\n".join(rows[:200]) or "(empty directory)"


def read_file(path: str) -> str:
    target = _inside_workspace(path)
    if not target.is_file():
        raise ValueError(f"Not a file: {path}")
    size = target.stat().st_size
    if size > MAX_FILE_BYTES:
        raise ValueError(f"File is {size} bytes; limit is {MAX_FILE_BYTES} bytes.")
    try:
        return target.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Only UTF-8 text files can be read.") from exc


def git_status() -> str:
    result = subprocess.run(
        ["git", "status", "--short", "--branch"], cwd=ROOT,
        capture_output=True, text=True, timeout=10, check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "git status failed")
    return result.stdout.strip() or "Working tree clean."


CHECK_COMMANDS = {
    "structure": ["python3", "scripts/check-workspace.py"],
    "python-tests": ["python3", "-m", "unittest", "discover", "-s", "tests"],
    "shell-syntax": ["sh", "-n", "scripts/install.sh"],
    "lua-syntax": ["sh", "-c", "find init.lua lua -type f -name '*.lua' -print0 | xargs -0 -r -n1 luac -p"],
    "tmux-config": ["tmux", "-f", "tmux/tmux.conf", "-L", "roda-check", "new-session", "-d"],
}


def run_check(check: str, approve=None) -> str:
    if check not in CHECK_COMMANDS:
        raise ValueError("Unsupported check. Arbitrary shell execution is disabled.")
    if approve is None or not approve(check, tuple(CHECK_COMMANDS[check])):
        return f"Approval denied; check '{check}' was not run."
    result = subprocess.run(
        CHECK_COMMANDS[check], cwd=ROOT, capture_output=True, text=True,
        timeout=120, check=False,
    )
    output = (result.stdout + result.stderr).strip()
    if check == "tmux-config" and result.returncode == 0:
        subprocess.run(
            ["tmux", "-L", "roda-check", "kill-server"], cwd=ROOT,
            capture_output=True, text=True, timeout=10, check=False,
        )
    return f"exit_code={result.returncode}\n{output}".strip()


def call_tool(name: str, arguments: dict, approve=None) -> str:
    if name == "workspace_list_files":
        return list_files(arguments.get("path", "."))
    if name == "workspace_read_file":
        return read_file(arguments["path"])
    if name == "workspace_git_status":
        return git_status()
    if name == "workspace_run_check":
        return run_check(arguments["check"], approve=approve)
    raise ValueError(f"Unknown tool: {name}")
