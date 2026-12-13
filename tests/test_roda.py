"""Unit tests for RODA's local safety boundary."""
import unittest
from unittest.mock import patch
from roda import tools
from roda.config import Settings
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
        with self.assertRaises(ValueError):
            tools.read_file(".env")
    def test_reject_unknown_command(self):
        with self.assertRaises(ValueError):
            tools.run_check("arbitrary-shell")
    def test_model_is_required(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(ValueError, "RODA_MODEL is required"):
                Settings.from_env()
    def test_local_backend_defaults(self):
        with patch.dict("os.environ", {"RODA_MODEL": "test-model"}, clear=True):
            settings = Settings.from_env()
        self.assertEqual(settings.base_url, "http://127.0.0.1:11434/v1")
        self.assertEqual(settings.model, "test-model")
if __name__ == "__main__":
    unittest.main()
