"""Command-line entry point for RODA local agent."""

import argparse
import sys
import urllib.error
import urllib.request

from .config import Settings
from .client import RodaClient
from .tools import ROOT


def doctor():
    print("RODA local agent diagnostics")
    print(f"Workspace: {ROOT}")
    try:
        settings = Settings.from_env()
    except (ValueError, OSError) as exc:
        print(f"Configuration: NOT READY — {exc}")
        return 2
    print(f"Backend: {settings.base_url}")
    print(f"Model: {settings.model}")
    request = urllib.request.Request(settings.base_url + "/models")
    if settings.api_key:
        request.add_header("Authorization", f"Bearer {settings.api_key}")
    try:
        with urllib.request.urlopen(request, timeout=min(settings.timeout, 10)) as response:
            print(f"Backend health: HTTP {response.status}")
            payload = response.read(4096).decode("utf-8", errors="replace")
            print(f"Models response: {payload[:1000]}")
    except (urllib.error.URLError, urllib.error.HTTPError) as exc:
        print(f"Backend health: NOT REACHABLE — {exc}")
        return 1
    return 0


def terminal_approval(check, command):
    print("\nRODA requests permission to run a predefined validation check.")
    print(f"Check: {check}")
    print(f"Command: {' '.join(command)}")
    print("Only this fixed validation command will run; no shell text from the model is executed.")
    try:
        answer = input("Approve this check? Type 'yes' to run: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nApproval canceled.")
        return False
    return answer == "yes"


def terminal_edit_approval(path, diff):
    print("\nRODA proposes a workspace file edit.")
    print(f"Target: {path}")
    print("Review the complete diff below. Approval applies to this file change only.")
    print(diff)
    try:
        answer = input("Apply this exact edit? Type 'yes' to apply: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nEdit approval canceled.")
        return False
    return answer == "yes"


def chat():
    try:
        client = RodaClient(
            Settings.from_env(),
            approval_callback=terminal_approval,
            edit_approval_callback=terminal_edit_approval,
        )
    except ValueError as exc:
        print(f"RODA configuration error: {exc}", file=sys.stderr)
        return 2
    print("RODA AI local session. Type /exit to quit; /reset clears context; /plan <task> creates a plan only.")
    print("File edits and validation checks require separate, explicit terminal approval.")
    print("Edits are limited to existing, non-hidden UTF-8 files; backups and an audit record are kept.\n")
    history = []
    while True:
        try:
            prompt = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nRODA session closed.")
            return 0
        if not prompt:
            continue
        if prompt in {"/exit", "/quit"}:
            return 0
        if prompt == "/reset":
            history.clear()
            print("Conversation context cleared.")
            continue
        try:
            if prompt.startswith("/plan "):
                answer = client.plan(prompt[6:].strip(), history)
            else:
                answer = client.ask(prompt, history)
            history.extend([{"role": "user", "content": prompt}, {"role": "assistant", "content": answer}])
            print(f"roda> {answer}\n")
        except (RuntimeError, OSError) as exc:
            print(f"RODA error: {exc}", file=sys.stderr)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="roda", description="RODA local workspace engineering agent")
    parser.add_argument("command", choices=["doctor", "chat"], help="diagnose backend or start a chat")
    args = parser.parse_args(argv)
    return doctor() if args.command == "doctor" else chat()
