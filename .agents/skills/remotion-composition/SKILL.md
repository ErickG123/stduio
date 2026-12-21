---
name: remotion-composition
description: Build and validate deterministic Remotion compositions for Mangá Atlas formats.
---

# Remotion composition

Use when creating or modifying a Remotion composition, transition, animation, or render configuration. Do not use for editorial clip selection or transcription-only tasks.

- Read `AGENTS.md`, relevant composition and tokens, then `.agents/references/video-formats.md` and `.agents/references/visual-identity.md`.
- Keep frame output deterministic. Read variable content from typed props/manifests; never hard-code project-specific copy in reusable components.
- Apply `.agents/references/editing-standard.md` when building the shared long/Short layouts. Center on the actual frame with symmetric margins, inspect glyph overflow and keep release date/time/CTA wording in project manifests.
- Register compositions in the Remotion root and check both aspect ratios and safe areas.
- Run `npm run typecheck`, `npm run list`, relevant tests and a preview render. Inspect representative frames before claiming visual completion.
