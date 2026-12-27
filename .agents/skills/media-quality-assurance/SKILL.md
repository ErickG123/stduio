---
name: media-quality-assurance
description: Validate source media, manifests, captions, audio and rendered frames with evidence.
---

# Media quality assurance

Use before marking a production stage complete. Do not infer audiovisual quality from successful TypeScript compilation.

- Read `.agents/references/quality-standards.md`, the project checklist and manifest.
- Read `.agents/references/edit-review-protocol.md` for cut/layout regression checks and `.agents/references/media-export-validation.md` for technical delivery. Use `scripts/check-export.py` in this skill folder with the actual media/FPS/report paths; add `--decode` for a full read and `--reference-audio` only when unchanged copied audio is expected. A technical pass is not editorial approval, listening or a Windows-player test.
- Compare the render against `.agents/references/editing-standard.md`: actual center, symmetric margins, no text overflow, complete covers/logos, exact cut boundaries and a CTA matching the launch phase/date. Verify every editorial transition and caption cue.
- Nos Shorts, confira se o painel entra e sai junto da fala correspondente, sem pulo na imagem ou na legenda, se nada importante é cortado nas bordas quando ele sai e se cada arte de apoio tem relação com a fala.
- Leia `voz.md` e a medição do arquivo exportado: trechos ainda baixos, avisos de ruído e volume final. Ouça o trecho mais baixo antes e depois.
- Run static checks, unit/integration tests, ffprobe validation and contact-sheet generation.
- Inspect rendered frames at beginning, middle, end and every editorial transition. Listen for speech clarity, silence, clipping and sync.
- Inspect short motion windows and contiguous boundary frames around every changed event: before, fade in, steady card, fade out and after. For a shared compositor fault, inspect all occurrences using it, not just the first reported example. Compare the active insertion list so removing one repetition never silently removes another approved appearance.
- Check caption timing, spelling, safe areas and collisions with covers/subjects.
- Write exact commands, results, failures and approvals to project QA/status. Leave blocked checks pending.
- For H.264 delivery, inspect SPS profile/pixel format across all segments and transitions, not only initial stream metadata. Reject mixed Baseline/High/High 4:4:4 streams even if FFmpeg decodes them. Encode with uniform profile/level and explicit yuv420p after the last filter; preserve low-memory monitored processing. Record whether actual Windows-player playback was verified.
- `npm run long -- <id> qa` e `npm run shorts -- <id> qa` chamam o `check-export.py`, medem o volume, geram a folha de quadros e conferem nitidez, cor, quadros repetidos e formato (`quality.json`), conforme "Qualidade do render" em `docs/architecture/pipeline.md`. `npm run test:pipeline` testa os fluxos com vídeo sintético. Se a RAM livre estiver abaixo de 25%, os testes de render são pulados: registre como não executados.
