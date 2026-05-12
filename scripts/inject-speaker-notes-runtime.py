#!/usr/bin/env python3
"""Add the MVP Slides speaker-notes runtime to an existing HTML deck.

Usage:
    python <skill-dir>/scripts/inject-speaker-notes-runtime.py path/to/deck.html
    python <skill-dir>/scripts/inject-speaker-notes-runtime.py path/to/deck.html --inline
    python <skill-dir>/scripts/inject-speaker-notes-runtime.py path/to/deck.html --force

Default mode copies assets/mvp-presenter-runtime.js next to the deck under
assets/ and inserts a script tag. --inline embeds the runtime directly.
Use --force to refresh an already-linked runtime asset.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


MARKER = "mvp-presenter-runtime"


def inject(html_path: Path, inline: bool, force: bool) -> None:
    skill_dir = Path(__file__).resolve().parent.parent
    runtime = skill_dir / "assets" / "mvp-presenter-runtime.js"
    if not runtime.exists():
        raise SystemExit(f"Runtime not found: {runtime}")

    text = html_path.read_text(encoding="utf-8")
    if MARKER in text:
        linked = 'src="assets/mvp-presenter-runtime.js"' in text or "src='assets/mvp-presenter-runtime.js'" in text
        if force and linked and not inline:
            assets_dir = html_path.parent / "assets"
            assets_dir.mkdir(exist_ok=True)
            shutil.copy2(runtime, assets_dir / runtime.name)
            print(f"Refreshed speaker-notes runtime asset for {html_path}")
            return
        print(f"Runtime already present in {html_path}")
        return

    if inline:
        script = "\n<script>\n" + runtime.read_text(encoding="utf-8") + "\n</script>\n"
    else:
        assets_dir = html_path.parent / "assets"
        assets_dir.mkdir(exist_ok=True)
        shutil.copy2(runtime, assets_dir / runtime.name)
        script = f'\n<script src="assets/{runtime.name}"></script>\n'

    lower = text.lower()
    idx = lower.rfind("</body>")
    if idx >= 0:
        text = text[:idx] + script + text[idx:]
    else:
        text = text + script

    html_path.write_text(text, encoding="utf-8")
    print(f"Injected speaker-notes runtime into {html_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("html_file")
    parser.add_argument("--inline", action="store_true", help="Embed the runtime directly instead of linking assets/mvp-presenter-runtime.js")
    parser.add_argument("--force", action="store_true", help="Refresh an already-linked assets/mvp-presenter-runtime.js runtime")
    args = parser.parse_args()

    html_path = Path(args.html_file).expanduser().resolve()
    if not html_path.exists():
        raise SystemExit(f"File not found: {html_path}")
    inject(html_path, args.inline, args.force)


if __name__ == "__main__":
    main()
