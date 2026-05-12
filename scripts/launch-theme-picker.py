#!/usr/bin/env python3
"""Launch the MVP Slides design-system picker.

The picker reads a design collection shaped like:

    theme-names.json
    generated-site-design-systems/<slug>/DESIGN.md
    theme-picker-cards/<slug>.png

It serves a local HTML picker, writes the selected design contract to JSON,
and exits after a browser selection. Use --select for non-browser fallback.
"""

from __future__ import annotations

import argparse
import html
import json
import mimetypes
import os
import sys
import threading
import time
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse


FALLBACK_COLLECTION = Path(r"C:\Users\Rasv\Documents\New project 6\design-md-collection")


def default_collection() -> Path:
    env = os.environ.get("MVP_SLIDES_DESIGN_COLLECTION")
    if env:
        return Path(env).expanduser()

    local = Path.cwd() / "design-md-collection"
    if local.exists():
        return local

    return FALLBACK_COLLECTION


def ensure_inside(root: Path, candidate: Path) -> Path:
    root = root.resolve()
    candidate = candidate.resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        raise SystemExit(f"Refusing path outside design collection: {candidate}") from None
    return candidate


def load_themes(collection: Path) -> list[dict[str, str]]:
    collection = collection.expanduser().resolve()
    index_path = collection / "theme-names.json"
    if not index_path.exists():
        raise SystemExit(f"Missing index file: {index_path}")

    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {index_path}: {exc}") from None

    if not isinstance(index, dict) or not index:
        raise SystemExit(f"Index must be a non-empty object: {index_path}")

    themes: list[dict[str, str]] = []
    for slug, item in index.items():
        if not isinstance(slug, str) or not slug:
            raise SystemExit("Each theme entry must have a non-empty slug key.")
        if not isinstance(item, dict):
            raise SystemExit(f"Theme entry must be an object: {slug}")

        name = item.get("themeName")
        rel_design = item.get("path")
        if not isinstance(name, str) or not name:
            raise SystemExit(f"Missing themeName for slug: {slug}")
        if not isinstance(rel_design, str) or not rel_design:
            raise SystemExit(f"Missing DESIGN.md path for slug: {slug}")

        design_path = ensure_inside(collection, collection / rel_design)
        image_path = ensure_inside(collection, collection / "theme-picker-cards" / f"{slug}.png")
        if not design_path.is_file():
            raise SystemExit(f"Missing DESIGN.md for {slug}: {design_path}")
        if not image_path.is_file():
            raise SystemExit(f"Missing picker card image for {slug}: {image_path}")

        themes.append(
            {
                "slug": slug,
                "themeName": name,
                "designPath": str(design_path),
                "imagePath": str(image_path),
                "imageFile": f"{slug}.png",
            }
        )

    return themes


def theme_by_slug(collection: Path, slug: str) -> dict[str, str]:
    for theme in load_themes(collection):
        if theme["slug"] == slug:
            return theme
    raise SystemExit(f"Unknown theme slug: {slug}")


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path = path.expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def write_selection(collection: Path, selection_out: Path, slug: str) -> dict[str, str]:
    theme = theme_by_slug(collection, slug)
    payload = {
        "slug": theme["slug"],
        "themeName": theme["themeName"],
        "designPath": theme["designPath"],
        "imagePath": theme["imagePath"],
        "selectedAt": datetime.now(timezone.utc).isoformat(),
    }
    write_json_atomic(selection_out, payload)
    return theme


def render_picker_html(themes: list[dict[str, str]]) -> str:
    cards = []
    for theme in themes:
        slug = html.escape(theme["slug"], quote=True)
        name = html.escape(theme["themeName"])
        image = html.escape(theme["imageFile"], quote=True)
        cards.append(
            f"""
            <article class="theme-card" data-slug="{slug}">
              <button class="card-button" type="button" aria-label="Select {name}" data-slug="{slug}">
                <img src="/cards/{image}" alt="{name} preview" loading="lazy">
                <span class="card-meta">
                  <strong>{name}</strong>
                  <span>{slug}</span>
                </span>
              </button>
            </article>
            """
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MVP Slides Theme Picker</title>
<style>
:root {{
  color-scheme: light;
  --bg: #f5f3ed;
  --ink: #151515;
  --muted: #6f6a60;
  --line: #d8d1c3;
  --accent: #1f6b54;
  --accent-ink: #ffffff;
  --surface: #fffdf8;
  --shadow: 0 18px 50px rgba(31, 26, 18, .14);
}}
* {{ box-sizing: border-box; }}
html, body {{ min-height: 100%; }}
body {{
  margin: 0;
  background:
    radial-gradient(circle at top left, rgba(31, 107, 84, .13), transparent 34rem),
    linear-gradient(135deg, #fbfaf6 0%, var(--bg) 100%);
  color: var(--ink);
  font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
main {{
  width: min(1180px, calc(100vw - 32px));
  margin: 0 auto;
  padding: 48px 0 56px;
}}
.topbar {{
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 28px;
}}
h1 {{
  margin: 0;
  font-size: clamp(34px, 5vw, 74px);
  line-height: .95;
  letter-spacing: 0;
}}
.subcopy {{
  margin: 14px 0 0;
  max-width: 680px;
  color: var(--muted);
  font-size: clamp(15px, 2vw, 18px);
  line-height: 1.55;
}}
.status {{
  min-width: 220px;
  border: 1px solid var(--line);
  background: rgba(255,255,255,.68);
  border-radius: 8px;
  padding: 13px 15px;
  color: var(--muted);
  font-size: 14px;
}}
.grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  gap: 18px;
}}
.theme-card {{
  min-width: 0;
}}
.card-button {{
  appearance: none;
  width: 100%;
  padding: 0;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface);
  color: inherit;
  text-align: left;
  cursor: pointer;
  overflow: hidden;
  box-shadow: 0 1px 0 rgba(0,0,0,.04);
  transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}}
.card-button:hover,
.card-button:focus-visible {{
  transform: translateY(-3px);
  border-color: rgba(31, 107, 84, .55);
  box-shadow: var(--shadow);
  outline: none;
}}
.card-button.is-selected {{
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(31, 107, 84, .16), var(--shadow);
}}
img {{
  display: block;
  width: 100%;
  aspect-ratio: 4 / 3;
  object-fit: cover;
  background: #e6e0d5;
}}
.card-meta {{
  display: grid;
  gap: 4px;
  padding: 14px 15px 15px;
}}
.card-meta strong {{
  font-size: 16px;
  line-height: 1.2;
}}
.card-meta span {{
  color: var(--muted);
  font-size: 12px;
  line-height: 1.3;
  word-break: break-word;
}}
@media (max-width: 720px) {{
  main {{ width: min(100vw - 24px, 1180px); padding-top: 28px; }}
  .topbar {{ display: block; }}
  .status {{ margin-top: 18px; }}
  .grid {{ grid-template-columns: 1fr; }}
}}
@media (prefers-reduced-motion: reduce) {{
  .card-button {{ transition: none; }}
  .card-button:hover, .card-button:focus-visible {{ transform: none; }}
}}
</style>
</head>
<body>
<main>
  <header class="topbar">
    <div>
      <h1>Choose a slide design system</h1>
      <p class="subcopy">Pick the visual direction for this deck. Codex will load the matching DESIGN.md and build the slides from that system.</p>
    </div>
    <div class="status" id="status">{len(themes)} design systems ready</div>
  </header>
  <section class="grid" aria-label="Available design systems">
    {''.join(cards)}
  </section>
</main>
<script>
const statusEl = document.getElementById('status');
async function selectTheme(slug, button) {{
  statusEl.textContent = 'Selecting ' + slug + '...';
  try {{
    const response = await fetch('/select', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{ slug }})
    }});
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'Selection failed');
    document.querySelectorAll('.card-button').forEach(el => el.classList.remove('is-selected'));
    button.classList.add('is-selected');
    statusEl.textContent = result.themeName + ' selected. Return to Codex.';
  }} catch (error) {{
    statusEl.textContent = 'Selection failed: ' + error.message;
  }}
}}
document.querySelectorAll('.card-button').forEach(button => {{
  button.addEventListener('click', () => selectTheme(button.dataset.slug, button));
}});
</script>
</body>
</html>"""


class PickerServer(ThreadingHTTPServer):
    def __init__(
        self,
        server_address: tuple[str, int],
        handler_class: type[BaseHTTPRequestHandler],
        collection: Path,
        selection_out: Path,
    ) -> None:
        super().__init__(server_address, handler_class)
        self.collection = collection.expanduser().resolve()
        self.selection_out = selection_out.expanduser().resolve()
        self.themes = load_themes(self.collection)
        self.themes_by_slug = {theme["slug"]: theme for theme in self.themes}
        self.selected = threading.Event()


class PickerHandler(BaseHTTPRequestHandler):
    server: PickerServer

    def log_message(self, format: str, *args: Any) -> None:
        return

    def send_bytes(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status: int, payload: dict[str, Any]) -> None:
        self.send_bytes(status, json.dumps(payload).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            body = render_picker_html(self.server.themes).encode("utf-8")
            self.send_bytes(200, body, "text/html; charset=utf-8")
            return
        if parsed.path == "/health":
            self.send_json(200, {"ok": True, "themes": len(self.server.themes)})
            return
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if parsed.path.startswith("/cards/"):
            image_name = Path(unquote(parsed.path.removeprefix("/cards/"))).name
            slug = image_name.removesuffix(".png")
            theme = self.server.themes_by_slug.get(slug)
            if not theme or theme["imageFile"] != image_name:
                self.send_json(404, {"error": "Unknown card image"})
                return
            image_path = Path(theme["imagePath"])
            content_type = mimetypes.guess_type(image_path.name)[0] or "application/octet-stream"
            self.send_bytes(200, image_path.read_bytes(), content_type)
            return
        self.send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/select":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            slug = payload.get("slug")
            if not isinstance(slug, str):
                raise ValueError("Missing slug")
            theme = write_selection(self.server.collection, self.server.selection_out, slug)
        except SystemExit as exc:
            self.send_json(400, {"error": str(exc)})
            return
        except Exception as exc:
            self.send_json(400, {"error": str(exc)})
            return

        self.send_json(
            200,
            {
                "ok": True,
                "slug": theme["slug"],
                "themeName": theme["themeName"],
                "selectionOut": str(self.server.selection_out),
            },
        )
        self.server.selected.set()
        threading.Thread(target=self._shutdown_soon, daemon=True).start()

    def _shutdown_soon(self) -> None:
        time.sleep(0.4)
        self.server.shutdown()


def serve_picker(collection: Path, selection_out: Path, host: str, port: int, open_browser: bool) -> str:
    server = PickerServer((host, port), PickerHandler, collection, selection_out)
    actual_port = int(server.server_address[1])
    url = f"http://{host}:{actual_port}/"
    print(f"Theme picker: {url}", flush=True)
    print(f"Selection output: {selection_out.expanduser().resolve()}", flush=True)
    if open_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nTheme picker stopped without a selection.", file=sys.stderr)
    finally:
        server.server_close()
    return url


def print_theme_list(collection: Path) -> None:
    for theme in load_themes(collection):
        print(f"{theme['slug']}\t{theme['themeName']}\t{theme['designPath']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Launch the MVP Slides design-system picker.")
    parser.add_argument("--collection", type=Path, default=default_collection(), help="Path to design-md-collection")
    parser.add_argument(
        "--selection-out",
        type=Path,
        default=Path.cwd() / ".mvp-slides" / "theme-selection.json",
        help="JSON file written after a selection",
    )
    parser.add_argument("--host", default="127.0.0.1", help="HTTP bind host")
    parser.add_argument("--port", type=int, default=0, help="HTTP port; 0 chooses a free port")
    parser.add_argument("--no-open", action="store_true", help="Do not open the browser automatically")
    parser.add_argument("--list", action="store_true", help="List available theme slugs and exit")
    parser.add_argument("--select", help="Write a selection directly by slug and exit")
    args = parser.parse_args()

    collection = args.collection.expanduser().resolve()
    selection_out = args.selection_out.expanduser().resolve()

    if args.list:
        print_theme_list(collection)
        return
    if args.select:
        theme = write_selection(collection, selection_out, args.select)
        print(f"Selected {theme['themeName']} ({theme['slug']})")
        print(selection_out)
        return

    serve_picker(collection, selection_out, args.host, args.port, not args.no_open)


if __name__ == "__main__":
    main()
