import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import stop_nudge  # noqa: E402


def tool(name, tool_input=None):
    return {
        "type": "assistant",
        "message": {"content": [{"type": "tool_use", "name": name, "input": tool_input or {}}]},
    }


class StopNudgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        os.environ["RECORDKEEPER_HOME"] = str(self.dir / "home")
        self.cwd = self.dir / "work"
        self.cwd.mkdir()
        self.transcript = self.dir / "t.jsonl"
        self.entries = []

    def tearDown(self):
        os.environ.pop("RECORDKEEPER_HOME", None)
        self.tmp.cleanup()

    def config(self, **values):
        home = self.dir / "home"
        home.mkdir(exist_ok=True)
        (home / "config.json").write_text(json.dumps(values))

    def add(self, *entries):
        self.entries.extend(entries)
        self.transcript.write_text(
            "\n".join(json.dumps(e) for e in self.entries) + "\nnot json\n", encoding="utf-8"
        )

    def run_hook(self, **extra):
        hook = {
            "session_id": "s1",
            "transcript_path": str(self.transcript),
            "cwd": str(self.cwd),
            "stop_hook_active": False,
        }
        hook.update(extra)
        return stop_nudge.decide(hook)

    def test_quiet_below_threshold(self):
        self.add(*[tool("Edit")] * 4, tool("Read"), tool("Bash"))
        self.assertIsNone(self.run_hook())

    def test_blocks_at_threshold_then_waits_for_more_edits(self):
        self.add(*[tool("Edit")] * 3, *[tool("Write")] * 2)
        result = self.run_hook()
        self.assertEqual(result["decision"], "block")
        self.assertIn("5 file edits", result["reason"])
        self.assertIsNone(self.run_hook())  # already nudged at this count
        self.add(*[tool("Edit")] * 5)
        self.assertEqual(self.run_hook()["decision"], "block")

    def test_worklog_write_resets_the_count(self):
        self.add(*[tool("Edit")] * 6)
        self.add(tool("mcp__basic-memory__bm_write", {"note_type": "worklog", "title": "x"}))
        self.add(*[tool("Edit")] * 2)
        self.assertIsNone(self.run_hook())

    def test_append_to_worklog_by_identifier_resets_the_count(self):
        self.add(*[tool("Edit")] * 6)
        self.add(tool("mcp__plugin_bm__bm_edit", {"identifier": "worklogs/relay/2026/2026-12-08 relay work log"}))
        self.assertIsNone(self.run_hook())

    def test_other_bm_writes_do_not_reset(self):
        self.add(*[tool("Edit")] * 6, tool("mcp__basic-memory__bm_write", {"directory": "decisions"}))
        self.assertEqual(self.run_hook()["decision"], "block")

    def test_stop_hook_active_never_blocks(self):
        self.add(*[tool("Edit")] * 10)
        self.assertIsNone(self.run_hook(stop_hook_active=True))

    def test_remind_and_off_modes(self):
        self.add(*[tool("Edit")] * 10)
        self.config(nudge="off")
        self.assertIsNone(self.run_hook())
        self.config(nudge="remind", nudgeAfterEdits=2)
        self.assertIn("systemMessage", self.run_hook())

    def test_repo_config_overrides_user_config(self):
        self.add(*[tool("Edit")] * 10)
        self.config(nudge="block")
        (self.cwd / ".recordkeeper.json").write_text(json.dumps({"nudge": "off"}))
        self.assertIsNone(self.run_hook())

    def test_missing_transcript_is_quiet(self):
        self.assertIsNone(self.run_hook(transcript_path=str(self.dir / "missing.jsonl")))


if __name__ == "__main__":
    unittest.main()
