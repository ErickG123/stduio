---
name: audio-post-production
description: Inspect and improve dialogue, music, noise and sync while preserving the creator's voice.
---

# Audio post-production

Use when editing or validating spoken audio, music, noise or transitions. Do not apply blanket denoising or normalization without listening and measurement.

- Read `.agents/references/quality-standards.md` and the project's audio/source report.
- Read audio decisions in `.agents/references/editing-standard.md`; preserve already-treated parent audio in derived cuts and measure again before considering more gain/normalization. Treat the approved v3 measurements as a case reference, not a universal filter.
- Preserve source files. Measure levels, detect silence/clipping and listen to source and render.
- Apply conservative filters and fades only when they solve an audible issue; document every change.
- Keep licensed music below narration and record its source/license. Never invent or add unlicensed tracks.
- Validate audio stream, duration, sync, peaks and intelligibility in the rendered MP4.
- For retakes or dry joins, read the cut section of `.agents/references/edit-review-protocol.md`. Inspect a short contextual window; preserve whole words/lead-ins and remove only the wrong attempt. Choose fades at the measured boundary instead of globally trimming two frames or applying a fixed crossfade to every join. Record overlap in the shared A/V/caption time map.
- In a visual-only revision, preserve the approved audio and compare encoded packets when stream copy is intended. A matching hash proves unchanged packets, not intelligibility. Record listening separately; do not re-normalize approved audio automatically.
- No fluxo longo, `audio.targetLufs` e `audio.truePeakDbtp` aplicam normalização em duas passagens. A referência do canal é -18 LUFS e -1,5 dBTP; use somente após medir e ouvir a gravação, nunca junto com `gainDb`, e não normalize de novo os Shorts tirados do master. Shorts feitos da gravação original usam -14 LUFS com `"limiter": true`.
