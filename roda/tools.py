"""Workspace tools with read-only inspection and approval-gated file edits."""
from pathlib import Path
import difflib
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 64 * 1024
BLOCKED_NAMES = {
    ".env", ".netrc", ".npmrc", ".pypirc", "id_rsa", "id_ed25519",
    "authorized_keys", "credentials",
}
BLOCKED_DIRS = {".ssh", ".aws", ".gnupg", ".kube", ".azure", ".docker"}
BLOCKED_PARTS = {".git", ".roda-backups", "backups"}


TOOL_SPECS = [
    {"type": "function", "function": {"name": "workspace_list_files", "description": "List visible workspace files under a relative directory.", "parameters": {"type": "object", "properties": {"path": {"type": "string", "default": "."}}, "required": []}}},
    {"type": "function", "function": {"name": "workspace_read_file", "description": "Read a UTF-8, non-secret text file inside the workspace (maximum 64 KiB).", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "workspace_git_status", "description": "Read git status for the workspace.", "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {"name": "workspace_run_check", "description": "Request a human-approved predefined validation check. Supported IDs: structure, python-tests, shell-syntax, lua-syntax, tmux-config.", "parameters": {"type": "object", "properties": {"check": {"type": "string", "enum": ["structure", "python-tests", "shell-syntax", "lua-syntax", "tmux-config"]}}, "required": ["check"]}}},
    {"type": "function", "function": {"name": "workspace_propose_file_edit", "description": "Propose replacing the contents of one existing UTF-8 text file inside the workspace. The terminal shows a diff and requires explicit human approval before writing. No new files, directories, secret files, or Git metadata can be edited.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
]


def _safe_path(relative: str, *, editing: bool = False) -> Path:
    raw = Path(relative)
    if raw.is_absolute():
        raise ValueError("Absolute paths are not permitted.")
    candidate = ROOT / raw
    current = ROOT
    for part in raw.parts:
        if part in {"", ".", ".."}:
            if part == "..":
                raise ValueError("Parent traversal is not permitted.")
            continue
        current = current / part
        if current.is_symlink():
            raise ValueError("Symlink paths are not permitted.")
    candidate = candidate.resolve(strict=False)
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValueError("Path escapes the workspace root.") from exc
    parts = {part.lower() for part in raw.parts}
    if parts & (BLOCKED_DIRS | BLOCKED_PARTS) or any(
        part in BLOCKED_NAMES or part.startswith(".env") or "secret" in part or "credential" in part
        or part.endswith((".pem", ".key"))
        for part in parts
    ):
        raise ValueError("Access to credential, secret, or protected paths is not permitted.")
    if editing and any(part.startswith(".") for part in raw.parts):
        raise ValueError("Hidden files and configuration metadata cannot be edited by RODA.")
    return candidate


def list_files(path: str = ".") -> str:
    directory = _safe_path(path)
    if not directory.is_dir():
        raise ValueError(f"Not a directory: {path}")
    rows = []
    for item in sorted(directory.iterdir(), key=lambda p: p.name.lower()):
        if item.name.startswith(".") or item.name == ".git":
            continue
        rows.append(item.name + ("/" if item.is_dir() else ""))
    return "\n".join(rows[:200]) or "(empty directory)"


def read_file(path: str) -> str:
    target = _safe_path(path)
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


def propose_file_edit(path: str, content: str, approve=None) -> str:
    target = _safe_path(path, editing=True)
    if not target.is_file():
        raise ValueError("RODA can edit existing regular files only; create files manually.")
    if target.stat().st_size > MAX_FILE_BYTES:
        raise ValueError("Existing file exceeds the 64 KiB edit limit.")
    if not isinstance(content, str) or len(content.encode("utf-8")) > MAX_FILE_BYTES:
        raise ValueError("Proposed content must be UTF-8 text no larger than 64 KiB.")
    old = target.read_text(encoding="utf-8")
    if old == content:
        return "No change: proposed content matches the current file."
    diff = "".join(difflib.unified_diff(
        old.splitlines(keepends=True), content.splitlines(keepends=True),
        fromfile=f"a/{path}", tofile=f"b/{path}",
    ))
    if approve is None or not approve(path, diff):
        return f"Approval denied; '{path}' was not changed.\n{diff[:12000]}"
    # Re-check the target after the approval prompt to avoid replacing a changed file.
    target = _safe_path(path, editing=True)
    current = target.read_text(encoding="utf-8")
    if current != old:
        return f"Edit canceled: '{path}' changed while approval was pending. Review a fresh diff."
    backup_dir = ROOT / ".roda-backups"
    backup_dir.mkdir(mode=0o700, exist_ok=True)
    stamp = str(time.time_ns())
    backup = backup_dir / f"{stamp}-{hashlib.sha256(path.encode()).hexdigest()[:12]}.bak"
    shutil.copy2(target, backup)
    fd, temporary = tempfile.mkstemp(prefix=".roda-edit-", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, target.stat().st_mode)
        os.replace(temporary, target)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    audit = ROOT / ".roda-backups" / "audit.jsonl"
    record = {
        "timestamp_ns": int(stamp), "path": path,
        "before_sha256": hashlib.sha256(old.encode()).hexdigest(),
        "after_sha256": hashlib.sha256(content.encode()).hexdigest(),
        "backup": backup.name,
    }
    with audit.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")
    return f"Applied approved edit to {path}. Backup: .roda-backups/{backup.name}\n{diff[:12000]}"


def call_tool(name: str, arguments: dict, approve=None, approve_edit=None) -> str:
    if name == "workspace_list_files":
        return list_files(arguments.get("path", "."))
    if name == "workspace_read_file":
        return read_file(arguments["path"])
    if name == "workspace_git_status":
        return git_status()
    if name == "workspace_run_check":
        return run_check(arguments["check"], approve=approve)
    if name == "workspace_propose_file_edit":
        return propose_file_edit(arguments["path"], arguments["content"], approve=approve_edit)
    raise ValueError(f"Unknown tool: {name}")
