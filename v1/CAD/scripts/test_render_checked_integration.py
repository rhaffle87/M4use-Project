"""File gate tests; no CAD process is started."""

import json
from pathlib import Path
import tempfile
import unittest

from render_checked_integration import digest, require_validated_input


class RenderGateTests(unittest.TestCase):
    def test_requires_matching_source_and_both_complete_scopes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "design.sc"
            source.write_bytes(b"validated-model")
            summary = folder / "summary.json"
            data = {"output_sha256": digest(source), "mechanical_ecad_status": "PASS_SCOPED"}
            summary.write_text(json.dumps(data))
            valid = {"count": 0, "interferences": [], "unchecked": [], "pairs_not_checked": 0,
                     "budget_exceeded": False, "truncated": False}
            paths = [folder / name for name in ("interference_mechanical_ecad.json", "interference_mechanical.json")]
            for path in paths:
                path.write_text(json.dumps(valid))
            self.assertEqual(require_validated_input(source, summary), data)
            for path in paths:
                path.write_text(json.dumps({**valid, "pairs_not_checked": 1}))
                with self.assertRaises(ValueError):
                    require_validated_input(source, summary)
                path.write_text(json.dumps(valid))
            source.write_bytes(b"different-model")
            with self.assertRaises(ValueError):
                require_validated_input(source, summary)


if __name__ == "__main__":
    unittest.main()
