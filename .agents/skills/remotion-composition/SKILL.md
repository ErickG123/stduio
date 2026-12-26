---
name: remotion-composition
description: Build and validate deterministic Remotion compositions for Mangá Atlas formats.
---

# Remotion composition

Use when creating or modifying a Remotion composition, transition, animation, or render configuration. Do not use for editorial clip selection or transcription-only tasks.

- Read `AGENTS.md`, relevant composition and tokens, then `.agents/references/video-formats.md` and `.agents/references/visual-identity.md`.
- Keep frame output deterministic. Read variable content from typed props/manifests; never hard-code project-specific copy in reusable components.
- Apply `.agents/references/editing-standard.md` when building the shared long/Short layouts. Center on the actual frame with symmetric margins, inspect glyph overflow and keep release date/time/CTA wording in project manifests.
- For motion planning and review, read `.agents/references/motion-review.md`; the approved channel intro is the movement reference.
- Register compositions in the Remotion root and check both aspect ratios and safe areas.
- For long-form overlays/transitions, read `.agents/references/edit-review-protocol.md`. Derive layout from the active event, not from a previous rendered master: central card = moving full-frame camera plus card opacity; lateral card = proportional side layout only during that event; correction-caption-only = full-frame camera. Keep central/lateral states exclusive and do not restart a fade at internal chunk boundaries.
- Use the bounded resource plan and `.agents/references/media-export-validation.md` for final encoding. Inspect entry/exit samples before rendering the full timeline; typecheck does not validate codec, motion or audio.
- Run `npm run typecheck`, `npm run list`, relevant tests and a preview render. Inspect representative frames before claiming visual completion.
