---
name: media-quality-assurance
description: Validate source media, manifests, captions, audio and rendered frames with evidence.
---

# Media quality assurance

Use before marking a production stage complete. Do not infer audiovisual quality from successful TypeScript compilation.

- Read `.agents/references/quality-standards.md`, the project checklist and manifest.
- Compare the render against `.agents/references/editing-standard.md`: actual center, symmetric margins, no text overflow, complete covers/logos, exact cut boundaries and a CTA matching the launch phase/date. Verify every editorial transition and caption cue.
- For reserved-header derived Shorts, verify full work title persistence through speech and confirm that support art actually matches the topic; an empty shot does not justify an unrelated cover overlay.
- Run static checks, unit/integration tests, ffprobe validation and contact-sheet generation.
- Inspect rendered frames at beginning, middle, end and every editorial transition. Listen for speech clarity, silence, clipping and sync.
- Check caption timing, spelling, safe areas and collisions with covers/subjects.
- Write exact commands, results, failures and approvals to project QA/status. Leave blocked checks pending.
