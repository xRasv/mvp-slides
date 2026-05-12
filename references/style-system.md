# Design System Application

Use this reference after the picker has produced `.mvp-slides/theme-selection.json` and the selected `DESIGN.md` has been loaded.

## Apply The Selected DESIGN.md

- Treat `DESIGN.md` as normative for tokens and explanatory for taste. Use exact token values when present; infer only when a deck-specific need is not covered.
- Build a small deck token layer from the selected design system: background, surface, text, muted text, accent, border, shadow, radii, spacing, typography, and motion.
- Define safe contrast pairs before designing slides: `--on-bg`, `--on-surface`, `--on-accent`, `--muted-on-bg`, and `--muted-on-surface`. Never reuse a color role on a background until it has been checked in the browser.
- Translate site/app component guidance into slide components: title slides, section dividers, quote slides, tables, KPI blocks, image frames, diagrams, code blocks, and closing slides.
- Use the matching picker card image as a quick visual memory aid, but do not use it as the deck UI itself.
- Preserve the design system's personality across all slides. Do not mix multiple design systems in one deck unless the user explicitly asks for a comparison.
- Keep deck legibility ahead of literal site fidelity: large display type, strong contrast, and uncluttered 16:9 composition matter more than reproducing a webpage layout.

## Modern Slide Composition

- Start each slide with one focal decision: a headline, a number, an image, a diagram, or a quote. Everything else supports that focal point.
- Use a consistent grid across the deck. Common patterns: 60/40 image-text, centered editorial title, two-column comparison, timeline rail, KPI row, or full-bleed image with protected text panel.
- Vary rhythm across adjacent slides. Do not repeat the same title-plus-three-cards layout three times in a row.
- Prefer fewer, larger elements over many tiny ones. A slide should be understandable in 3-5 seconds from the back of a room.
- Keep text blocks narrow enough to read: roughly 9-13 words per line for body copy and 3-7 words per line for large display copy.
- Align edges precisely. Headings, media frames, cards, and footers should share grid lines rather than floating by eye.
- Keep decoration subordinate. Decorative shapes, gradients, and textures may add atmosphere, but they must never compete with content or reduce contrast.
- Use a restrained radius system. Cards and panels should usually stay at 4-12px unless the selected `DESIGN.md` clearly calls for softer geometry.

## Image And Media Rules

- Decide the role of every image before styling it: informative, emotional, background, logo, screenshot, chart, or texture.
- Informative images, screenshots, charts, logos, and anything with text should use `object-fit: contain` or a crop-free frame. Do not crop important edges.
- Emotional or atmospheric images may use `object-fit: cover`, but set `object-position` deliberately and verify that faces, hands, products, and key context remain visible.
- Avoid full-bleed background photos unless the text sits in a separate panel or on a tested scrim/overlay. Text directly on busy imagery is usually a defect.
- Use stable aspect ratios for media frames, such as `aspect-ratio: 16 / 10`, `4 / 3`, `3 / 2`, or `1 / 1`. Do not let images resize unpredictably between viewports.
- When a crop is intentional, document it in CSS with `object-position` and verify it in desktop and short-height screenshots.
- Never stretch images. Keep `width: 100%`, `height: 100%`, and the correct `object-fit`; avoid manually setting both dimensions without a frame.
- Do not reuse the same content photo repeatedly unless it is a deliberate motif. Repetition makes decks feel unfinished.

## Contrast And Legibility

- Large display text can be expressive, but body text, labels, and speaker-facing controls must be immediately readable.
- Use strong contrast for all text. If unsure, change the surface or text token instead of shipping a borderline pairing.
- Place text on solid or semi-solid surfaces when the background is image-heavy, textured, gradient-heavy, or visually noisy.
- Muted text still needs contrast. Avoid pale gray text on white, beige, yellow, light green, or image backgrounds.
- Avoid colored text on colored surfaces unless the pair was chosen from the selected design system and verified in the browser.
- Use line-height generously: about 0.9-1.05 for huge display type, 1.05-1.2 for headings, and 1.35-1.6 for body copy.
- Do not use negative letter spacing. Keep letter spacing at `0` unless the selected design system explicitly requires uppercase tracking for labels.
- Check every viewport for text collision, wrapping, and clipped descenders. Fix with layout changes before shrinking type too far.

## Deck Token Checklist

Before building slides, extract or decide:

- Color roles: page background, primary surface, elevated surface, headline, body, muted text, accent, accent text, border, and warning/success if needed.
- Typography roles: display, section heading, body, captions, labels, code, and numeric/stat text.
- Layout roles: slide padding, content max width, grid gutters, media frame ratio, image fit behavior, card/panel radius, and diagram stroke style.
- Component roles: buttons or CTA treatments, callout cards, table styling, progress markers, image treatments, and quote treatment.
- Motion roles: one main reveal behavior and one optional emphasis behavior, both disabled or simplified for reduced motion.

## Anti-Generic Rules

- Avoid defaulting to Inter, Arial, Roboto, or system fonts for display type.
- Avoid generic indigo/purple gradients on white backgrounds.
- Avoid every slide being centered title plus identical cards.
- Use abstract CSS shapes, typography, data, screenshots, or product imagery before decorative illustrations.
- Commit to a point of view: calm editorial, precise corporate, loud launch, technical terminal, or tactile notebook.

## CSS Gotchas

Do not negate CSS functions directly:

```css
/* Wrong */
right: -clamp(28px, 3vw, 44px);

/* Right */
right: calc(-1 * clamp(28px, 3vw, 44px));
```
