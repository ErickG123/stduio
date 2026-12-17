---
name: media-quality-assurance
description: Validate source media, manifests, captions, audio and rendered frames with evidence.
---

# Media quality assurance

Use before marking a production stage complete. Do not infer audiovisual quality from successful TypeScript compilation.

- Read `.agents/references/quality-standards.md`, the project checklist and manifest.
- Run static checks, unit/integration tests, ffprobe validation and contact-sheet generation.
- Inspect rendered frames at beginning, middle, end and every editorial transition. Listen for speech clarity, silence, clipping and sync.
- Check caption timing, spelling, safe areas and collisions with covers/subjects.
- Write exact commands, results, failures and approvals to project QA/status. Leave blocked checks pending.
