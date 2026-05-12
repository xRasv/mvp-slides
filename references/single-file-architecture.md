# Single-File Architecture

Use this for portable decks: one `.html` file with inline CSS/JS and optional sibling `assets/` for images only.

## Required Structure

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Deck title</title>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?...">
  <style>
    :root {
      --bg-primary: #0a0f1c;
      --text-primary: #ffffff;
      --text-secondary: #9ca3af;
      --accent: #00ffcc;
      --font-display: "Clash Display", sans-serif;
      --font-body: "Satoshi", sans-serif;
      --title-size: clamp(2rem, 6vw, 5rem);
      --body-size: clamp(0.78rem, 1.35vw, 1.08rem);
      --slide-padding: clamp(1rem, 4vw, 4rem);
      --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
    }

    /* Paste full assets/viewport-base.css here. */
  </style>
</head>
<body>
  <div class="progress-bar" aria-hidden="true"></div>
  <nav class="nav-dots" aria-label="Slides"></nav>

  <main>
    <section class="slide title-slide" data-title="Title">
      <div class="slide-content">
        <h1 class="reveal">Title</h1>
        <p class="reveal">Subtitle</p>
      </div>
      <aside class="notes">Optional speaker notes.</aside>
    </section>
  </main>

  <!-- Speaker notes/presenter runtime. For a true single-file deck,
       inline the contents of assets/mvp-presenter-runtime.js here. -->
  <script src="assets/mvp-presenter-runtime.js"></script>
</body>
</html>
```

## Controller Requirements

Every portable deck should support:

- Arrow, Space, PageUp/PageDown, Home, End navigation.
- Touch/swipe on mobile.
- Progress indicator and optional nav dots.
- Hash deep links or an equivalent stable slide index.
- `.visible` or `.active` class toggling for animations.
- Reduced-motion behavior.

## Speaker Notes and Presenter View

If a portable deck includes `<aside class="notes">`, it must also include the MVP presenter runtime:

```html
<script src="assets/mvp-presenter-runtime.js"></script>
```

For a true single-file artifact, copy the full contents of `assets/mvp-presenter-runtime.js` into a final inline `<script>` block. For an existing deck, run the script from the skill folder:

```bash
python <skill-dir>/scripts/inject-speaker-notes-runtime.py path/to/deck.html --force
```

The runtime copies the working behavior from `html-ppt`: `N` opens the current slide's notes drawer, `S` opens a presenter popup with current/next iframe previews, speaker script, timer, and synchronized navigation.

## Inline Editing

Add browser editing only if the user asks for it or selected it during discovery.

Requirements:

- Hidden edit toggle, keyboard shortcut `E`, and clear active state.
- Save edits to `localStorage`.
- Export must remove edit-only DOM state before serializing HTML.
- Do not leave `contenteditable`, edit banners, dashed outlines, or active toggle classes in the exported file.

## Image Handling

- Use relative paths such as `assets/logo.png`, not absolute filesystem paths.
- Keep originals; write processed variants with a suffix like `_processed`.
- Resize oversized images before embedding or shipping.
- Constrain every image with `max-height: min(50vh, 400px)` unless it is an intentional full-bleed background.
- Wrap images in stable frames with `aspect-ratio`; set image `width: 100%`, `height: 100%`, and the right `object-fit`.
- Default informative images, screenshots, charts, logos, and text-bearing images to `object-fit: contain`.
- Use `object-fit: cover` only for atmospheric or intentionally cropped images, and always set `object-position` after checking the rendered crop.
- Never crop faces, logos, UI text, chart labels, or the primary subject by accident.
- When placing text over imagery, use a separate surface, scrim, or overlay and verify the result in a screenshot.
- Repeat logos only on title/closing or consistent chrome; do not repeat content images across slides.
