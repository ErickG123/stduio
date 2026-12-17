---
name: video-captions
description: Create, review, render and export accessible Mangá Atlas captions in JSON, SRT and VTT.
---

# Video captions

Use for caption generation, synchronization, visual styling, SRT/VTT, or caption review. Do not use to transcribe without audio/transcript access.

- Read `.agents/references/caption-style-guide.md` and `.agents/references/video-formats.md`.
- Reuse `@remotion/captions` APIs already pinned in package.json. Prefer native caption cues for block captions and `createTikTokStyleCaptions()` for verified word-timed tokens.
- Keep provider timestamps in milliseconds; validate ordering, duration, punctuation, max two lines, Unicode, contrast and platform safe areas.
- Use the glossary for exact configured correction only. Flag uncertain spans instead of guessing.
- Export reviewed JSON, SRT and VTT. Render and inspect the actual caption position in every target aspect ratio.
