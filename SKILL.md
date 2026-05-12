---
name: mvp-slides
description: Use when creating, converting, improving, exporting, or deploying slide decks, web presentations, HTML slides, PowerPoint PPTX conversions, pitch decks, talk slides, training decks, reports, presenter-mode decks, speaker notes, or design-system-driven visual previews. Includes an interactive local picker for selecting a DESIGN.md-based deck direction.
---

# MVP Slides

Create polished browser-first slide decks. Use the smallest reliable artifact that satisfies the user: a portable single HTML file, a template/runtime deck, or a converted PPTX. Start new decks from a selected `DESIGN.md` design system unless the user already supplied a concrete visual direction. Visual quality is part of the deliverable: slides must look clean, modern, legible, and intentional after browser verification, not merely contain the requested content.

## Design System Picker Flow

Use this flow before outlining a new deck unless the user has already provided a design slug, a `DESIGN.md` path, or a strict brand/style direction.

1. Launch the local picker:

```bash
python <skill-dir>/scripts/launch-theme-picker.py --collection "C:\Users\Rasv\Documents\New project 6\design-md-collection" --selection-out ".mvp-slides/theme-selection.json"
```

2. Wait for the user to select a card in the browser. The script exits after selection and writes `.mvp-slides/theme-selection.json`.
3. Read the selection JSON, then load only the chosen `DESIGN.md`.
4. Treat the selected `DESIGN.md` as the deck's visual source of truth: colors, typography, spacing, radii, components, imagery style, and voice.
5. If the browser picker cannot be used, list choices with `python <skill-dir>/scripts/launch-theme-picker.py --list`, ask the user for a slug, then write the selection with `--select SLUG`.

The design collection uses slugs as join keys:

- Index: `C:\Users\Rasv\Documents\New project 6\design-md-collection\theme-names.json`
- Design files: `generated-site-design-systems/<slug>/DESIGN.md`
- Picker cards: `theme-picker-cards/<slug>.png`

## Mode Choice

Choose one mode before writing files:

| User need | Mode | Best source idea |
| --- | --- | --- |
| Fast custom deck, easy sharing, inline editing, no asset folder | Portable single-file HTML | `frontend-slides` |
| Presenter view, speaker notes, layout catalog, reusable templates | Template/runtime deck | `html-ppt` |
| Existing `.pptx` content | PPTX conversion | `frontend-slides` extraction plus MVP styling |
| Existing HTML slides | Enhancement | Shared viewport and quality rules |

Resolve apparent conflicts this way:

- Deck runtime stays zero-build. Optional scripts may use Python, Node, Playwright, or Vercel only for conversion/export/deploy.
- Start from templates when using template/runtime mode. For portable mode, treat `references/single-file-architecture.md` and `assets/viewport-base.css` as the template.
- Ask only for missing essentials. If the user provides rich content, choose good defaults, state them briefly, and proceed.
- Design-system selection is used when taste is unclear. Skip it when the user already gave a brand, mood, visual reference, design slug, or `DESIGN.md`.
- Motion is an accent, not decoration. Use one main animation idea per slide and always support reduced motion.

## Workflow

1. **Clarify the job.** Identify audience, length, source material, output format, language, visual direction, and whether the user needs presenter notes or browser editing.
2. **Choose a design system.** Use the picker flow when no design slug or concrete visual direction is provided. After selection, read `.mvp-slides/theme-selection.json`, load the selected `DESIGN.md`, and follow `references/style-system.md` for applying it to slides.
3. **Outline first.** Convert the content into a slide-by-slide outline. Split dense content before designing; never plan a slide that must scroll.
4. **Build in the chosen mode.**
   - Portable: write one self-contained `.html` file with inline CSS/JS, using `assets/viewport-base.css`. If notes or presenter view are needed, include `assets/mvp-presenter-runtime.js` by copying it beside the deck or inlining it.
   - Template/runtime: run `python <skill-dir>/scripts/scaffold-deck.py <output-dir> [--template TEMPLATE]`, then replace template content.
   - PPTX: run `python <skill-dir>/scripts/extract-pptx.py input.pptx output-dir`, confirm extracted content when needed, then generate HTML. If the user provides legacy `.ppt`, ask them to convert/export it to `.pptx` first.
5. **Design QA before delivery.** Inspect the rendered deck, not just the source. Check desktop, 1280x720, short-height around 600px, and a mobile/narrow viewport when relevant. Fix clipping, overflow, cropped subjects, low contrast, missing assets, broken fonts, awkward text, and any slide that looks template-like or unfinished.
6. **Deliver or export.** For PDF, run `node <skill-dir>/scripts/export-pdf.mjs deck.html [out.pdf]`. For deployment, package local assets with the deck and use the user's preferred hosting/Vercel flow.

## Running Bundled Scripts

Resolve script paths relative to this skill folder, not the user's project. If unsure, use an absolute path such as `C:\Users\Rasv\.codex\skills\mvp-slides\scripts\scaffold-deck.py`.

Useful commands:

```bash
python <skill-dir>/scripts/scaffold-deck.py --list-templates
python <skill-dir>/scripts/launch-theme-picker.py --collection "C:\Users\Rasv\Documents\New project 6\design-md-collection" --selection-out ".mvp-slides/theme-selection.json"
python <skill-dir>/scripts/launch-theme-picker.py --collection "C:\Users\Rasv\Documents\New project 6\design-md-collection" --list
python <skill-dir>/scripts/launch-theme-picker.py --collection "C:\Users\Rasv\Documents\New project 6\design-md-collection" --select mineral-intelligence --selection-out ".mvp-slides/theme-selection.json"
python <skill-dir>/scripts/scaffold-deck.py <output-dir> --template presenter-mode-reveal
python <skill-dir>/scripts/inject-speaker-notes-runtime.py <deck.html> --force
python <skill-dir>/scripts/validate-speaker-notes.py <deck.html>
python <skill-dir>/scripts/extract-pptx.py <input.pptx> <output-dir>
node <skill-dir>/scripts/export-pdf.mjs <deck.html> [output.pdf]
```

## Quality Bar

- Beauty is a blocking requirement. Do not deliver a deck that has obvious crop mistakes, low contrast, accidental overlap, generic spacing, placeholder-looking sections, or visual drift from the chosen `DESIGN.md`.
- Every slide fits in `100vh`/`100dvh` with `overflow: hidden`; if content overflows, split it.
- Use `clamp()` for slide typography and spacing. Do not use fixed large text sizes that only work at 16:9 desktop.
- Use distinctive typography and a deliberate palette. Avoid generic purple-on-white gradients, system-font-only display type, and identical card grids.
- Use CSS variables/tokens for colors, spacing, radii, shadows, and typography.
- Keep slide density modest: one main idea, 4-6 bullets max, 6 cards max, 8-10 code lines max.
- Use one strong focal point per slide. Prefer clean grids, strong alignment, generous negative space, and purposeful hierarchy over filling the canvas.
- Never place light text on light backgrounds or dark text on dark backgrounds. Body-size text needs strong contrast; add a solid/tinted surface behind text instead of relying on hope over imagery.
- Images must preserve the subject. Do not crop faces, people, logos, product UI, charts, or important text unless the crop is intentional and verified in screenshots. Default to `object-fit: contain` for informative images and use intentional `object-position` for decorative crops.
- Avoid text over busy imagery unless there is a tested overlay, scrim, blur, or separate panel that keeps every word readable.
- Do not use cards as filler. Use cards only for real repeated items; avoid nested cards and repeated identical card grids across consecutive slides.
- Check button/control/chrome typography. UI labels, counters, presenter controls, nav, tags, and captions must look designed, not browser-default.
- Use semantic sections, keyboard navigation, readable focus states, and `prefers-reduced-motion`.
- Keep presenter-only narration inside `<aside class="notes">` or `.notes`, never visible on the slide.
- When a deck has speaker notes, `N` must open the current notes drawer and `S` must open presenter view. Do not ship notes markup without the runtime that displays it.
- When the user asks for speaker notes, a talk, or presenter mode, every slide must include notes and `python <skill-dir>/scripts/validate-speaker-notes.py <deck.html>` must pass before delivery.
- Use local relative paths for images. Avoid absolute filesystem paths in generated HTML.

## When to Load References

| File | Load when |
| --- | --- |
| `references/style-system.md` | Applying the selected `DESIGN.md` to deck visuals |
| `references/single-file-architecture.md` | Building a portable one-file deck or adding inline editing |
| `references/template-runtime.md` | Using bundled templates, layouts, animations, or scaffold script |
| `references/presenter-mode.md` | User asks for a talk, speaker notes, presenter view, teleprompter, or script |
| `references/quality-checklist.md` | Before saying the deck is done, exported, or ready to share; always load for final visual QA |

## Bundled Resources

- `assets/viewport-base.css`: mandatory responsive base for portable decks.
- `assets/mvp-presenter-runtime.js`: html-ppt-style notes drawer and presenter popup for portable/custom decks.
- `assets/html-ppt/`: bundled template/runtime assets adapted from `html-ppt-skill` under its MIT license.
- `assets/licenses/`: MIT license notices for bundled/adapted source material.
- `scripts/scaffold-deck.py`: copy a template/runtime deck into an output folder with local assets.
- `scripts/launch-theme-picker.py`: launch the local DESIGN.md picker or write a slug selection directly.
- `scripts/inject-speaker-notes-runtime.py`: add the presenter runtime to an existing HTML deck.
- `scripts/validate-speaker-notes.py`: confirm every slide has notes and the presenter runtime is linked/inlined.
- `scripts/extract-pptx.py`: extract PPTX text, notes, and images to JSON/assets.
- `scripts/export-pdf.mjs`: render `.slide` elements to a PDF using Playwright.
