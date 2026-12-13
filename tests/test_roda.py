"""Unit tests for RODA's local safety boundary and approval flow."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from roda import tools
from roda.config import Settings
from roda.client import RodaClient


class WorkspaceToolTests(unittest.TestCase):
    def test_read_file_inside_workspace(self):
        self.assertIn("RODA", tools.read_file(".roda/agents/englishscript.md"))

    def test_reject_parent_traversal(self):
        with self.assertRaises(ValueError):
            tools.read_file("../../etc/passwd")

    def test_reject_git_internals(self):
        with self.assertRaises(ValueError):
            tools.read_file(".git/config")

    def test_reject_secret_files(self):
        for path in (".env", ".envrc", ".ssh/id_ed25519", "secrets/token.txt"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                tools.read_file(path)

    def test_reject_unknown_command(self):
        with self.assertRaises(ValueError):
            tools.run_check("arbitrary-shell", approve=lambda *_: True)

    @patch("roda.tools.subprocess.run")
    def test_check_is_denied_without_approval(self, run):
        result = tools.run_check("python-tests")
        self.assertIn("Approval denied", result)
        run.assert_not_called()

    @patch("roda.tools.subprocess.run")
    def test_check_runs_only_after_explicit_approval(self, run):
        run.return_value.returncode = 0
        run.return_value.stdout = "all tests passed"
        run.return_value.stderr = ""
        result = tools.run_check("python-tests", approve=lambda *_: True)
        self.assertIn("exit_code=0", result)
        run.assert_called_once()

    def test_model_is_required(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(ValueError, "RODA_MODEL is required"):
                Settings.from_env()

    def test_local_backend_defaults(self):
        with patch.dict("os.environ", {"RODA_MODEL": "test-model"}, clear=True):
            settings = Settings.from_env()
        self.assertEqual(settings.base_url, "http://127.0.0.1:11434/v1")
        self.assertEqual(settings.model, "test-model")

    def test_tool_round_trip(self):
        settings = Settings("http://localhost:11434/v1", "test", None, 10, 2)
        client = RodaClient(settings)
        client._post = lambda payload: {
            "choices": [{"message": {
                "role": "assistant",
                "tool_calls": [{
                    "id": "call-1",
                    "function": {
                        "name": "workspace_read_file",
                        "arguments": json.dumps({"path": "README.md"}),
                    },
                }],
            }}]
        } if len([m for m in payload["messages"] if m.get("role") == "tool"]) == 0 else {
            "choices": [{"message": {"role": "assistant", "content": "Read complete."}}]
        }
        self.assertEqual(client.complete([{"role": "user", "content": "Read README"}]), "Read complete.")

    def test_plan_mode_never_advertises_tools(self):
        settings = Settings("http://localhost:11434/v1", "test", None, 10, 2)
        client = RodaClient(settings)
        seen = {}
        def fake_post(payload):
            seen.update(payload)
            return {"choices": [{"message": {"role": "assistant", "content": "1. Inspect files."}}]}
        client._post = fake_post
        self.assertIn("Inspect files", client.plan("review this"))
        self.assertNotIn("tools", seen)
        self.assertNotIn("tool_choice", seen)

    def test_file_edit_denied_without_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "README.md"
            target.write_text("before\n", encoding="utf-8")
            with patch.object(tools, "ROOT", root):
                result = tools.propose_file_edit("README.md", "after\n")
            self.assertIn("Approval denied", result)
            self.assertEqual(target.read_text(encoding="utf-8"), "before\n")
            self.assertFalse((root / ".roda-backups").exists())

    def test_approved_file_edit_creates_backup_and_audit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "README.md"
            target.write_text("before\n", encoding="utf-8")
            seen = {}
            def approve(path, diff):
                seen["path"] = path
                seen["diff"] = diff
                return True
            with patch.object(tools, "ROOT", root):
                result = tools.propose_file_edit("README.md", "after\n", approve=approve)
            self.assertEqual(target.read_text(encoding="utf-8"), "after\n")
            self.assertEqual(seen["path"], "README.md")
            self.assertIn("-before", seen["diff"])
            self.assertIn("+after", seen["diff"])
            self.assertIn("Applied approved edit", result)
            backup_dir = root / ".roda-backups"
            backups = list(backup_dir.glob("*.bak"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(encoding="utf-8"), "before\n")
            audit = json.loads((backup_dir / "audit.jsonl").read_text(encoding="utf-8"))
            self.assertEqual(audit["path"], "README.md")

    def test_file_edit_rejects_hidden_and_secret_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("ok", encoding="utf-8")
            with patch.object(tools, "ROOT", root):
                for path in (".env", ".git/config", ".config/settings", "../outside"):
                    with self.subTest(path=path), self.assertRaises(ValueError):
                        tools.propose_file_edit(path, "new", approve=lambda *_: True)

    def test_file_edit_requires_existing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with patch.object(tools, "ROOT", root):
                with self.assertRaises(ValueError):
                    tools.propose_file_edit("new.txt", "content", approve=lambda *_: True)

    def test_file_edit_cancels_if_target_changes_during_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "README.md"
            target.write_text("before\n", encoding="utf-8")
            def change_then_approve(path, diff):
                target.write_text("changed externally\n", encoding="utf-8")
                return True
            with patch.object(tools, "ROOT", root):
                result = tools.propose_file_edit("README.md", "after\n", approve=change_then_approve)
            self.assertIn("changed while approval was pending", result)
            self.assertEqual(target.read_text(encoding="utf-8"), "changed externally\n")


if __name__ == "__main__":
    unittest.main()
