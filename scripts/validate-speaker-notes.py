#!/usr/bin/env python3
"""Validate speaker-note support in an MVP Slides HTML deck."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path


NOTE_CLASSES = {"notes", "speaker-notes"}
RUNTIME_MARKER = "mvp-presenter-runtime"


@dataclass
class Report:
    ok: bool
    slide_count: int
    notes_count: int
    errors: list[str]


def class_tokens(attrs: list[tuple[str, str | None]]) -> set[str]:
    for name, value in attrs:
        if name.lower() == "class" and value:
            return set(value.split())
    return set()


class SpeakerNotesParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.slide_has_notes: list[bool] = []
        self.runtime_present = False
        self.active_slides: list[int] = []
        self.element_stack: list[int | None] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_lower = [(name.lower(), value) for name, value in attrs]
        classes = class_tokens(attrs_lower)
        slide_index: int | None = None

        if "slide" in classes:
            slide_index = len(self.slide_has_notes)
            self.slide_has_notes.append(False)
            self.active_slides.append(slide_index)

        if self.active_slides and (classes & NOTE_CLASSES):
            self.slide_has_notes[self.active_slides[-1]] = True

        if tag.lower() == "script":
            for name, value in attrs_lower:
                if name == "src" and value and RUNTIME_MARKER in value:
                    self.runtime_present = True

        self.element_stack.append(slide_index)

    def handle_endtag(self, tag: str) -> None:
        if not self.element_stack:
            return
        slide_index = self.element_stack.pop()
        if slide_index is not None and self.active_slides and self.active_slides[-1] == slide_index:
            self.active_slides.pop()

    def handle_data(self, data: str) -> None:
        if RUNTIME_MARKER in data:
            self.runtime_present = True


def validate(html_path: Path) -> Report:
    html_path = html_path.expanduser().resolve()
    if not html_path.exists():
        raise SystemExit(f"File not found: {html_path}")

    parser = SpeakerNotesParser()
    parser.feed(html_path.read_text(encoding="utf-8"))

    errors: list[str] = []
    if not parser.slide_has_notes:
        errors.append("no slides found")
    if not parser.runtime_present:
        errors.append("missing presenter runtime")

    for index, has_notes in enumerate(parser.slide_has_notes, start=1):
        if not has_notes:
            errors.append(f"slide {index} missing notes")

    return Report(
        ok=not errors,
        slide_count=len(parser.slide_has_notes),
        notes_count=sum(1 for has_notes in parser.slide_has_notes if has_notes),
        errors=errors,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate speaker-note support in an HTML deck.")
    parser.add_argument("html_file")
    args = parser.parse_args()

    report = validate(Path(args.html_file))
    print(f"slides: {report.slide_count}")
    print(f"slides with notes: {report.notes_count}")
    if report.errors:
        for error in report.errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print("speaker notes validation passed")


if __name__ == "__main__":
    main()
