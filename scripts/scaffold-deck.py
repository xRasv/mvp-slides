#!/usr/bin/env python3
"""Scaffold an MVP Slides template/runtime deck.

Usage:
    python <skill-dir>/scripts/scaffold-deck.py output-dir [--template deck]
    python <skill-dir>/scripts/scaffold-deck.py --list-templates

Templates come from assets/html-ppt/templates. The output is self-contained:
index.html, optional style.css, and a local assets/ folder.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def copytree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def rewrite_paths(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    replacements = {
        "../../../assets/": "assets/",
        "../../assets/": "assets/",
        "../assets/": "assets/",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def scaffold(output_dir: Path, template: str, force: bool) -> None:
    script_dir = Path(__file__).resolve().parent
    skill_dir = script_dir.parent
    html_ppt = skill_dir / "assets" / "html-ppt"
    source_assets = html_ppt / "assets"
    templates = html_ppt / "templates"

    if not source_assets.exists() or not templates.exists():
        raise SystemExit("Bundled html-ppt assets/templates are missing.")

    if output_dir.exists() and any(output_dir.iterdir()) and not force:
        raise SystemExit(f"Output directory is not empty: {output_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)
    copytree(source_assets, output_dir / "assets")

    if template == "deck":
        source = templates / "deck.html"
        if not source.exists():
            raise SystemExit("Starter deck template is missing.")
        target = output_dir / "index.html"
        shutil.copy2(source, target)
        rewrite_paths(target)
        return

    source_dir = templates / "full-decks" / template
    if not source_dir.exists():
        available = sorted(p.name for p in (templates / "full-decks").iterdir() if p.is_dir())
        raise SystemExit(f"Unknown template '{template}'. Available: {', '.join(available)}")

    for item in source_dir.iterdir():
        target = output_dir / item.name
        if item.is_dir():
            copytree(item, target)
        else:
            shutil.copy2(item, target)

    for html_file in output_dir.rglob("*.html"):
        rewrite_paths(html_file)
    for css_file in output_dir.rglob("*.css"):
        rewrite_paths(css_file)


def list_templates() -> None:
    skill_dir = Path(__file__).resolve().parent.parent
    templates = skill_dir / "assets" / "html-ppt" / "templates"
    full_decks = templates / "full-decks"
    names = ["deck"]
    if full_decks.exists():
        names.extend(sorted(p.name for p in full_decks.iterdir() if p.is_dir()))
    for name in names:
        print(name)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", nargs="?", help="Destination folder for the deck")
    parser.add_argument("--template", default="deck", help="deck or a full-deck template name")
    parser.add_argument("--force", action="store_true", help="Allow replacing generated assets in an existing folder")
    parser.add_argument("--list-templates", action="store_true", help="List available template names and exit")
    args = parser.parse_args()

    if args.list_templates:
        list_templates()
        return
    if not args.output_dir:
        parser.error("output_dir is required unless --list-templates is used")

    out = Path(args.output_dir).expanduser().resolve()
    scaffold(out, args.template, args.force)
    print(f"Created deck at {out}")
    print(f"Open {out / 'index.html'} in a browser.")


if __name__ == "__main__":
    main()
