from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "launch-theme-picker.py"


def load_module():
    spec = importlib.util.spec_from_file_location("launch_theme_picker", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ThemePickerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "generated-site-design-systems" / "mineral-intelligence").mkdir(parents=True)
        (self.root / "generated-site-design-systems" / "mineral-intelligence" / "DESIGN.md").write_text(
            "---\nname: Mineral Intelligence\n---\n\n## Overview\n",
            encoding="utf-8",
        )
        (self.root / "theme-picker-cards").mkdir()
        (self.root / "theme-picker-cards" / "mineral-intelligence.png").write_bytes(b"png")
        (self.root / "theme-names.json").write_text(
            json.dumps(
                {
                    "mineral-intelligence": {
                        "themeName": "Mineral Intelligence",
                        "path": "generated-site-design-systems/mineral-intelligence/DESIGN.md",
                    }
                }
            ),
            encoding="utf-8",
        )
        self.module = load_module()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_load_themes_joins_index_design_file_and_card_image(self) -> None:
        themes = self.module.load_themes(self.root)

        self.assertEqual(len(themes), 1)
        theme = themes[0]
        self.assertEqual(theme["slug"], "mineral-intelligence")
        self.assertEqual(theme["themeName"], "Mineral Intelligence")
        self.assertTrue(Path(theme["designPath"]).is_file())
        self.assertTrue(Path(theme["imagePath"]).is_file())

    def test_render_picker_html_contains_cards_and_selection_endpoint(self) -> None:
        html = self.module.render_picker_html(self.module.load_themes(self.root))

        self.assertIn("Mineral Intelligence", html)
        self.assertIn("mineral-intelligence.png", html)
        self.assertIn("/select", html)
        self.assertIn("data-slug=\"mineral-intelligence\"", html)

    def test_write_selection_outputs_selected_design_contract(self) -> None:
        out = self.root / ".mvp-slides" / "theme-selection.json"
        theme = self.module.write_selection(self.root, out, "mineral-intelligence")

        payload = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(payload["slug"], "mineral-intelligence")
        self.assertEqual(payload["themeName"], "Mineral Intelligence")
        self.assertEqual(payload["designPath"], theme["designPath"])
        self.assertEqual(payload["imagePath"], theme["imagePath"])

    def test_write_selection_rejects_unknown_slug(self) -> None:
        with self.assertRaises(SystemExit):
            self.module.write_selection(self.root, self.root / "selection.json", "missing")


if __name__ == "__main__":
    unittest.main()
