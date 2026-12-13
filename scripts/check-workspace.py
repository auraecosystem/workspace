#!/usr/bin/env python3
"""Static integrity checks for the Aura Terminal Workstation."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    init = (ROOT / "init.lua").read_text(encoding="utf-8")
    lazy = (ROOT / "lua" / "Config" / "lazy.lua").read_text(encoding="utf-8")
    for module in re.findall(r'require\\(["\\']([^"\\']+)["\\']\\)', init):
        module_path = ROOT / "lua" / (module.replace(".", "/") + ".lua")
        if not module_path.is_file():
            fail(f"init.lua imports {module!r}, but {module_path.relative_to(ROOT)} is missing")
    if 'setup("Plug-ins"' not in lazy:
        fail("lazy.nvim must load the case-sensitive lua/Plug-ins directory")
    required = [
        "lua/Plug-ins/englishscript.lua", "roda/__init__.py", "roda/__main__.py",
        "roda/cli.py", "roda/client.py", "roda/tools.py", "docs/roda-runtime.md",
        "tests/test_roda.py", ".roda/agents/englishscript.md",
    ]
    for relative in required:
        if not (ROOT / relative).is_file():
            fail(f"Required workspace file is missing: {relative}")
    gitmodules = (ROOT / ".gitmodules").read_text(encoding="utf-8")
    if "path = projects/englishscript" not in gitmodules:
        fail(".gitmodules does not declare projects/englishscript")
    result = subprocess.run(["git", "ls-tree", "HEAD", "projects/englishscript"], cwd=ROOT, check=False, capture_output=True, text=True)
    if result.returncode != 0 or "160000 commit" not in result.stdout:
        fail("projects/englishscript is not recorded as a Git submodule gitlink")
    print("Workspace static integrity checks passed.")


if __name__ == "__main__":
    main()
