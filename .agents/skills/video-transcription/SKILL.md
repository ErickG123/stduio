---
name: video-transcription
description: Produce reusable Portuguese transcripts with timestamps using a configured local Whisper model or imported transcript.
---

# Video transcription

Use when speech needs transcript or caption timing. Do not use when there is no speech, no audio, or when the user asks only for visual analysis.

- Read `.agents/references/editorial-guidelines.md` and `.agents/references/caption-style-guide.md`.
- Prefer local `whisper-cli` with `MA_WHISPER_MODEL`; never call a paid API unless the user configured and authorized it.
- Preserve raw output. Write normalized and reviewed transcripts separately, with timestamps and confidence where the provider supplies them.
- Apply only explicit glossary aliases; do not substitute words based on rough similarity. Flag uncertainty for review.
- Preserve word timestamps when available. Never fabricate per-word timing from sentence captions.
