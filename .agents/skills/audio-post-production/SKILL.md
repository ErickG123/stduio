---
name: audio-post-production
description: Inspect and improve dialogue, music, noise and sync while preserving the creator's voice.
---

# Audio post-production

Use when editing or validating spoken audio, music, noise or transitions. Do not add denoising or tone correction beyond what the voice analysis asks for.

- Read `.agents/references/quality-standards.md` and the project's audio/source report.
- Read audio decisions in `.agents/references/editing-standard.md`; preserve already-treated parent audio in derived cuts and measure again before considering more gain/normalization.
- Preserve source files. Measure levels, detect silence/clipping and listen to source and render.
- Apply conservative filters and fades only when they solve an audible issue; document every change.
- Keep licensed music below narration and record its source/license. Never invent or add unlicensed tracks.
- Validate audio stream, duration, sync, peaks and intelligibility in the rendered MP4.
- For retakes or dry joins, read the cut section of `.agents/references/edit-review-protocol.md`. Inspect a short contextual window; preserve whole words/lead-ins and remove only the wrong attempt. Choose fades at the measured boundary instead of globally trimming two frames or applying a fixed crossfade to every join. Record overlap in the shared A/V/caption time map.
- In a visual-only revision, preserve the approved audio and compare encoded packets when stream copy is intended. A matching hash proves unchanged packets, not intelligibility. Record listening separately; do not re-normalize approved audio automatically.
- Todo vídeo, longo ou Short, passa pela análise de voz: rode `audio`, leia `voz.md` e ouça `voz-antes.wav` e `voz-depois.wav` nos trechos listados antes do render. Passos em "Áudio", em `docs/architecture/pipeline.md`; valores em `.agents/references/editing-standard.md`.
- O padrão é -16 LUFS com voz nivelada por trecho, de leve. Não aumente o volume nem a força do nivelamento por conta própria: a -14 LUFS Erick achou a voz estourada e igual demais. A gravação vem do microfone do celular, perto de Erick e sem ventilador: não recomende microfone externo como requisito. Não trate de novo um Short tirado de um master pronto.
