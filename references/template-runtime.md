# Template Runtime

Use this when a deck should be built from the bundled template/runtime system instead of a single inline file.

## Scaffold

```bash
python <skill-dir>/scripts/scaffold-deck.py --list-templates
python <skill-dir>/scripts/scaffold-deck.py path/to/output --template deck
python <skill-dir>/scripts/scaffold-deck.py path/to/output --template pitch-deck
python <skill-dir>/scripts/scaffold-deck.py path/to/output --template presenter-mode-reveal
```

The script copies `assets/html-ppt/assets/` into the output folder as `assets/`, copies the selected template, and rewrites asset paths so the output folder is self-contained.

## Available Full-Deck Templates

| Template | Use for |
| --- | --- |
| `pitch-deck` | Startup/investor pitch |
| `product-launch` | Product reveal, feature announcement |
| `tech-sharing` | Engineering talk or knowledge share |
| `weekly-report` | Team status or operating review |
| `course-module` | Lesson/training module |
| `presenter-mode-reveal` | Talk with speaker script and presenter view |
| `xhs-post` | 3:4 social image-card sequence |
| `xhs-white-editorial` | White editorial social/report style |
| `xhs-pastel-card` | Soft pastel lifestyle or social cards |
| `graphify-dark-graph` | Knowledge graph or relationship-heavy topic |
| `knowledge-arch-blueprint` | Architecture/system explanation |
| `hermes-cyber-terminal` | Terminal/cyber review |
| `obsidian-claude-gradient` | Dark gradient AI/product narrative |
| `testing-safety-alert` | Safety/testing/risk deck |
| `dir-key-nav-minimal` | Minimal keyboard-navigation demo |

## Single-Page Layouts

Use these as slide building blocks. Copy a `<section class="slide">` block and replace content while preserving class structure.

- Openers: `cover`, `toc`, `section-divider`
- Text: `bullets`, `two-column`, `three-column`, `big-quote`
- Data: `stat-highlight`, `kpi-grid`, `table`, `chart-bar`, `chart-line`, `chart-pie`, `chart-radar`
- Code: `code`, `diff`, `terminal`
- Flows: `flow-diagram`, `timeline`, `roadmap`, `mindmap`, `arch-diagram`, `process-steps`, `gantt`
- Comparison: `comparison`, `pros-cons`, `todo-checklist`
- Visual: `image-hero`, `image-grid`
- Close: `cta`, `thanks`

Do not repeat the same layout twice in a row unless the repetition is intentional.

## Runtime Features

The bundled runtime supports:

- Keyboard navigation: arrows, Space, PageUp/PageDown, Home/End.
- `O` overview.
- `S` presenter window when notes are present.
- `N` quick notes overlay.
- `#/N` slide deep links.
- Progress bar and slide numbers.

## Template Rules

- Keep one `.slide` per logical page.
- Use existing tokens and utility classes before inventing new CSS.
- Keep speaker notes in `.notes`/`aside.notes`.
- Keep template CSS scoped when starting from a full-deck template.
- Add `data-title` to each slide for overview mode.
- Use one accent animation per slide. Prefer `fade-up`, `rise-in`, or staggered lists for body slides.
- Treat templates as structure, not finished design. Replace demo colors, demo spacing, and demo imagery with the selected `DESIGN.md` token system.
- Do not preserve a template layout if it causes image crops, weak contrast, over-dense cards, or awkward wrapping. Adapt the layout to the content.
- After replacing content, inspect every slide in the browser. Template inheritance can create hidden overflow, low-contrast text, or cropped media even when the source HTML looks fine.
- Prefer `object-fit: contain` for screenshots, logos, charts, and text-bearing images. Use `cover` only for atmospheric images with verified `object-position`.
- Avoid stacking multiple template card sections back to back. Use section dividers, quotes, statistics, timelines, or image-led layouts to create rhythm.
- Keep presenter controls, progress indicators, and slide numbers clear of important content at all verified viewport sizes.
