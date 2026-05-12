# Presenter Mode

Use presenter mode when the user mentions a talk, live presentation, speaker notes, presenter view, teleprompter, narration script, rehearsal, or fear of forgetting what to say.

## Recommended Path

For template/runtime decks, start from the bundled html-ppt template:

```bash
python <skill-dir>/scripts/scaffold-deck.py path/to/talk --template presenter-mode-reveal
```

Then replace the visible content and notes.

For portable or custom HTML decks, include the copied html-ppt-style runtime:

```html
<script src="assets/mvp-presenter-runtime.js"></script>
```

If the deck already exists, inject it:

```bash
python <skill-dir>/scripts/inject-speaker-notes-runtime.py path/to/deck.html --force
```

Before delivery, validate the contract:

```bash
python <skill-dir>/scripts/validate-speaker-notes.py path/to/deck.html
```

## Notes Rules

- Put narration in `<aside class="notes">` or `<div class="notes">`.
- Never put presenter-only cues on the visible slide.
- Notes should be prompts, not prose to read word-for-word.
- Use bold keywords and separate transition sentences into their own short paragraphs.
- For a rehearsed talk, aim for roughly 150-300 words per slide.
- Write in spoken language. Prefer natural transitions over formal report phrasing.

## Required Markup

```html
<section class="slide" data-title="Problem">
  <h2 class="h2">The visible audience-facing point</h2>
  <p class="lede">Short supporting copy.</p>
  <aside class="notes">
    <p>Open with the <strong>one sentence version</strong> of the problem.</p>
    <p>Then connect it to the next slide.</p>
  </aside>
</section>
```

## Verification

- Confirm `assets/mvp-presenter-runtime.js` is linked or inlined for portable/custom decks. Template/runtime decks should use `assets/runtime.js` from the bundled html-ppt assets.
- Run `scripts/validate-speaker-notes.py` and fix every reported slide before browser verification.
- Press `N` and confirm the notes drawer shows the current slide's notes.
- Press `S` and confirm the presenter window opens.
- Confirm current slide, next slide, notes, and timer are usable.
- Navigate in both windows and confirm they stay in sync.
- Check notes are readable and scrollable.
- Confirm the audience window never shows notes.
