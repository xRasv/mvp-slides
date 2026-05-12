from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate-speaker-notes.py"


def load_module():
    spec = importlib.util.spec_from_file_location("validate_speaker_notes", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class SpeakerNotesValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.module = load_module()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write_html(self, body: str) -> Path:
        path = self.root / "deck.html"
        path.write_text(body, encoding="utf-8")
        return path

    def test_passes_when_every_slide_has_notes_and_runtime(self) -> None:
        path = self.write_html(
            """
            <main class="deck">
              <section class="slide"><h1>One</h1><aside class="notes">Talk one</aside></section>
              <section class="slide"><h1>Two</h1><div class="speaker-notes">Talk two</div></section>
            </main>
            <script src="assets/mvp-presenter-runtime.js"></script>
            """
        )

        report = self.module.validate(path)

        self.assertTrue(report.ok)
        self.assertEqual(report.slide_count, 2)
        self.assertEqual(report.notes_count, 2)

    def test_fails_when_runtime_is_missing(self) -> None:
        path = self.write_html(
            """
            <section class="slide"><aside class="notes">Talk one</aside></section>
            """
        )

        report = self.module.validate(path)

        self.assertFalse(report.ok)
        self.assertIn("missing presenter runtime", report.errors)

    def test_fails_when_a_slide_is_missing_notes(self) -> None:
        path = self.write_html(
            """
            <section class="slide"><aside class="notes">Talk one</aside></section>
            <section class="slide"><h1>No notes</h1></section>
            <script src="assets/mvp-presenter-runtime.js"></script>
            """
        )

        report = self.module.validate(path)

        self.assertFalse(report.ok)
        self.assertIn("slide 2 missing notes", report.errors)


if __name__ == "__main__":
    unittest.main()
