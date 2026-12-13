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
    print("No file edits, installs, arbitrary shell commands, or Git writes are permitted.")
    try:
        answer = input("Approve this check? Type 'yes' to run: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nApproval canceled.")
        return False
    return answer == "yes"


def chat():
    try:
        client = RodaClient(Settings.from_env(), approval_callback=terminal_approval)
    except ValueError as exc:
        print(f"RODA configuration error: {exc}", file=sys.stderr)
        return 2
    print("RODA AI local session. Type /exit to quit; /reset clears context; /plan <task> creates a plan only.")
    print("Checks require explicit terminal approval. File writes and arbitrary commands remain disabled.\n")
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
