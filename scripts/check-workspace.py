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

    required_modules = re.findall(r'require\(["\']([^"\']+)["\']\)', init)
    for module in required_modules:
        module_path = ROOT / "lua" / (module.replace(".", "/") + ".lua")
        if not module_path.is_file():
            fail(f"init.lua imports {module!r}, but {module_path.relative_to(ROOT)} is missing")

    if 'setup("Plug-ins"' not in lazy:
        fail("lazy.nvim must load the case-sensitive lua/Plug-ins directory")
    if not (ROOT / "lua" / "Plug-ins" / "englishscript.lua").is_file():
        fail("EnglishScript Neovim integration is missing")

    gitmodules = (ROOT / ".gitmodules").read_text(encoding="utf-8")
    if 'path = projects/englishscript' not in gitmodules:
        fail(".gitmodules does not declare projects/englishscript")

    if not (ROOT / ".roda" / "agents" / "englishscript.md").is_file():
        fail("RODA AI EnglishScript agent contract is missing")

    result = subprocess.run(
        ["git", "ls-tree", "HEAD", "projects/englishscript"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0 or "160000 commit" not in result.stdout:
        fail("projects/englishscript is not recorded as a Git submodule gitlink")

    print("Workspace static integrity checks passed.")


if __name__ == "__main__":
    main()
