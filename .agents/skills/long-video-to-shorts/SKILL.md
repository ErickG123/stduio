---
name: long-video-to-shorts
description: Analyze a supplied long video and propose contextual vertical clips for review and approval.
---

# Long video to Shorts

Use for cuts derived from a horizontal parent video. Do not use for 9:16 recordings or when no parent/transcript is supplied.

- Read `docs/CLIP_WORKFLOW.md`, `.agents/references/editorial-guidelines.md` and the source project's metadata/transcript/contact sheets.
- Inspect speech context and sampled real frames. Heuristic scores are suggestions, never proof that the content is compelling or visually safe.
- Propose 3–6 non-duplicate candidates when evidence supports them; include source range, hook, rationale, confidence, context dependencies and crop decision.
- Keep each clip unapproved until editorial approval is recorded in its manifest.
- Re-time captions to the exact kept source range and inspect the real start/middle/end frames before approval/render.
