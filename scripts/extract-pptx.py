#!/usr/bin/env python3
"""Extract text, notes, and images from a PowerPoint .pptx file.

Usage:
    python <skill-dir>/scripts/extract-pptx.py input.pptx output-dir

Requires:
    pip install python-pptx
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def require_pptx():
    try:
        from pptx import Presentation  # type: ignore
    except ImportError as exc:
        raise SystemExit("Missing dependency: pip install python-pptx") from exc
    return Presentation


def extract(input_file: Path, output_dir: Path) -> list[dict]:
    Presentation = require_pptx()
    prs = Presentation(str(input_file))
    assets_dir = output_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    slides: list[dict] = []

    for slide_index, slide in enumerate(prs.slides, start=1):
        data = {
            "number": slide_index,
            "title": "",
            "content": [],
            "images": [],
            "notes": "",
        }

        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                text = shape.text.strip()
                if not text:
                    continue
                if shape == slide.shapes.title:
                    data["title"] = text
                else:
                    data["content"].append({"type": "text", "content": text})

            if getattr(shape, "shape_type", None) == 13:
                image = shape.image
                ext = image.ext
                name = f"slide{slide_index}_img{len(data['images']) + 1}.{ext}"
                image_path = assets_dir / name
                image_path.write_bytes(image.blob)
                data["images"].append(
                    {
                        "path": f"assets/{name}",
                        "width": int(shape.width),
                        "height": int(shape.height),
                    }
                )

        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
            data["notes"] = notes

        slides.append(data)

    return slides


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_pptx")
    parser.add_argument("output_dir")
    args = parser.parse_args()

    input_file = Path(args.input_pptx).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    if not input_file.exists():
        raise SystemExit(f"File not found: {input_file}")
    output_dir.mkdir(parents=True, exist_ok=True)

    slides = extract(input_file, output_dir)
    out_json = output_dir / "extracted-slides.json"
    out_json.write_text(json.dumps(slides, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Extracted {len(slides)} slides to {out_json}")
    for slide in slides:
        title = slide["title"] or "(no title)"
        print(f"Slide {slide['number']}: {title} - {len(slide['images'])} image(s)")


if __name__ == "__main__":
    main()
