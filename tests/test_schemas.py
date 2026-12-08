"""The seed schemas must parse as YAML and resolve to their note type.

Basic Memory finds a schema by normalizing its `entity` (CamelCase -> snake_case),
so `entity: WorkLog` would resolve to `work_log`, not `worklog`.
Run with: uv run --no-project --with pyyaml python -m unittest discover -s tests
"""

import re
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

SCHEMAS = Path(__file__).resolve().parent.parent / "schemas"
EXPECTED = {"worklog.md": "worklog", "meeting.md": "meeting"}


def snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


@unittest.skipIf(yaml is None, "pyyaml not installed")
class SchemaTest(unittest.TestCase):
    def test_schemas_parse_and_match_note_type(self):
        for filename, note_type in EXPECTED.items():
            text = (SCHEMAS / filename).read_text(encoding="utf-8")
            _, frontmatter, body = text.split("---\n", 2)
            meta = yaml.safe_load(frontmatter)
            self.assertEqual(meta["type"], "schema", filename)
            self.assertEqual(snake(meta["entity"]), note_type, filename)
            self.assertIsInstance(meta["schema"], dict, filename)
            self.assertIsInstance(meta["settings"]["frontmatter"], dict, filename)
            for key, value in {**meta["schema"], **meta["settings"]["frontmatter"]}.items():
                # an unquoted " #" would have been eaten as a YAML comment
                self.assertTrue(value, f"{filename}: {key} has no description")


if __name__ == "__main__":
    unittest.main()
