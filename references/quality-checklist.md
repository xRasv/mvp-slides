# Quality Checklist

Run this before claiming a deck is complete.

## Content

- [ ] The deck has a clear audience and purpose.
- [ ] Each slide has one main idea.
- [ ] Dense material is split across slides instead of crammed.
- [ ] Titles tell the story when skimmed.
- [ ] Speaker notes exist when the user asked for a talk or presenter mode.

## Visual Design

- [ ] Style fits the audience and content.
- [ ] Typography is distinctive and readable.
- [ ] Palette is deliberate, not generic AI-gradient default.
- [ ] Repeated components are consistent.
- [ ] Images/screenshots are sharp, relevant, and not distorted.
- [ ] The selected `DESIGN.md` is visibly reflected in palette, type, surfaces, spacing, and component treatment.
- [ ] Each slide has one clear focal point and a clean hierarchy.
- [ ] Adjacent slides vary layout rhythm instead of repeating identical card grids.
- [ ] Spacing feels intentional: aligned edges, consistent gutters, and enough negative space.
- [ ] No slide looks like a raw template, wireframe, placeholder, or generic AI deck.

## Contrast And Readability

- [ ] No white/light text sits on a white/light background.
- [ ] No dark text sits on a dark background.
- [ ] Body text, captions, labels, counters, and controls are readable at desktop and 1280x720.
- [ ] Text on images uses a solid panel, scrim, blur, or overlay with verified contrast.
- [ ] Muted text is still readable; pale gray-on-light combinations have been replaced.
- [ ] Long headings wrap intentionally and do not collide with images, nav, logos, or slide edges.
- [ ] No text is clipped, overlapped, or hidden behind fixed controls.

## Image QA

- [ ] Faces, people, hands, logos, product UI, charts, and text inside images are not accidentally cropped.
- [ ] Informative images and screenshots use crop-free framing unless the crop is explicitly intentional.
- [ ] Decorative full-bleed or cover images use deliberate `object-position` and were checked in screenshots.
- [ ] Images keep their aspect ratio and are not stretched.
- [ ] Image frames have stable dimensions across viewport sizes.
- [ ] Reused images are intentional; the deck does not repeat the same photo as filler.
- [ ] Alt text is meaningful for informative images and empty for decorative images.

## Viewport Fit

- [ ] Every `.slide` uses viewport-bound sizing and `overflow: hidden`.
- [ ] Text uses `clamp()` or equivalent responsive sizing.
- [ ] No slide needs scrolling.
- [ ] 1280x720 works.
- [ ] A short viewport around 600px high works.
- [ ] Mobile/narrow behavior is acceptable or intentionally unsupported for the use case.
- [ ] Browser screenshots were inspected at desktop, 1280x720, short-height, and mobile/narrow when relevant.
- [ ] Fixed controls, progress bars, presenter UI, or nav do not cover important slide content.

## Interaction

- [ ] Keyboard navigation works.
- [ ] Progress/dots/overview do not duplicate after reload.
- [ ] Animations trigger and respect `prefers-reduced-motion`.
- [ ] Presenter mode works if included.
- [ ] `scripts/validate-speaker-notes.py` passes when notes, presenter mode, or a talk script were requested.
- [ ] `N` opens current slide notes when notes markup exists.
- [ ] `S` opens current/next previews, speaker script, and timer when notes or presenter mode are requested.
- [ ] Inline editing, if included, exports a clean non-editing file.

## Assets and Export

- [ ] Local images use relative paths.
- [ ] Deploy/export folder includes every referenced asset.
- [ ] PDF export captures the final visual state of each slide.
- [ ] The final answer includes file path, slide count, style, and any verification caveat.
