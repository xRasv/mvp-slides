# MVP Slides

MVP Slides is a Codex skill for creating polished browser-first slide decks. It supports portable HTML decks, template/runtime decks, PPTX extraction, speaker notes, presenter view, PDF export, and visual style guidance.

## Install

Clone this repository into your Codex skills folder:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
git clone https://github.com/xRasv/mvp-slides "$env:USERPROFILE\.codex\skills\mvp-slides"
```

Restart Codex after installing.

The final path should look like this:

```text
C:\Users\<your-username>\.codex\skills\mvp-slides\SKILL.md
```

This skill is explicit-only: Codex should use it when you mention `$mvp-slides`, not automatically for every PowerPoint or slide request.

## Use

In Codex, ask:

```text
Use $mvp-slides to make me a slide deck about my topic.
```

For presenter notes:

```text
Use $mvp-slides to make a presentation with speaker notes and presenter view.
```

## What It Includes

- HTML slide deck workflows
- Bundled `html-ppt` templates, layouts, themes, and runtime assets
- Speaker notes and presenter view
- PPTX text/image extraction
- PDF export helper
- Style presets and quality checklist

## Useful Commands

List bundled templates:

```powershell
python "$env:USERPROFILE\.codex\skills\mvp-slides\scripts\scaffold-deck.py" --list-templates
```

Create a template deck:

```powershell
python "$env:USERPROFILE\.codex\skills\mvp-slides\scripts\scaffold-deck.py" ".\my-deck" --template presenter-mode-reveal
```

Add speaker notes runtime to an existing HTML deck:

```powershell
python "$env:USERPROFILE\.codex\skills\mvp-slides\scripts\inject-speaker-notes-runtime.py" ".\deck.html" --force
```

Extract a PPTX:

```powershell
python "$env:USERPROFILE\.codex\skills\mvp-slides\scripts\extract-pptx.py" ".\slides.pptx" ".\extracted"
```

## Notes

Some optional commands need extra tools:

- PPTX extraction requires `python-pptx`.
- PDF export requires Node.js and Playwright.

Bundled template/runtime assets include MIT-licensed source material from `html-ppt-skill` and `frontend-slides`; license notices are included under `assets/licenses/`.
