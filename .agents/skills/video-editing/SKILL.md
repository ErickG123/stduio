---
name: video-editing
description: Turn a supplied briefing and raw footage into a reviewable declarative edit.
---

# Video editing

Use for long-form YouTube edits, unboxings and reviews with supplied media. Do not use to invent narration or replace the creator's editorial approval.

- Read `.agents/references/editorial-guidelines.md`, the project brief, source report and media contact sheets.
- Read `.agents/references/editing-standard.md` for the creator's reusable cut, audio, lateral-art, caption and delivery decisions; keep project-specific dates/text separate.
- For every long edit/revision, read `.agents/references/edit-review-protocol.md`; use `.agents/templates/revision-plan.md` for revisions. Confirm the actual input-master timeline, the words/events that stay and the specific occurrence that changes. Later instructions supersede earlier decisions without erasing unrelated approved work.
- In horizontal 16:9 edits, show the side rail only while a related-art insert is visible. Scale the recording proportionally into the remaining area during that interval, then restore the footage to full-frame 16:9 outside it; never leave an empty reserved rail or permanently shrink the main video.
- Preserve originals. Identify clean takes, pauses and continuity from the actual footage and transcript.
- Keep an accessible local source copy and a clean camera timeline. Compose overlays from that base; do not repeatedly edit masters with lateral layouts already baked under central cards. A missing original requires checking retained sources and documenting any recovery/resolution limit.
- Protect the creator's system memory as a hard limit. Check available RAM before heavy media work and monitor during execution; thread limits alone do not guarantee low memory use.
- Never run renders or media analyses in parallel. Use short sequential segments for complex long edits, at most one filter thread and one codec thread by default. Use low resolution for layout previews and a short target-resolution test for RAM estimation. A simple monitored linear codec normalization can keep one continuous encoder as described in the protocol.
- Avoid filter graphs that decode the same long source through multiple simultaneous branches, large frame buffers, and in-memory concatenation. Use disk intermediates and release obsolete ones after validation.
- Stop a render if available memory falls below 25% or the system becomes sluggish. Do not retry the same configuration; redesign it to lower simultaneous decodes and segment size first. Keep heavy renders attended.
- Record source in/out, overlays, audio decisions and rationale in the project manifest/report.
- Keep one active insertion list with occurrence IDs, layout, mention, timings and fades; retired events remain history. Repeated assets can have distinct valid occurrences. Never remove all uses of a cover/collection when only one repetition was targeted.
- Use the least disruptive cuts that improve clarity. Keep captions synchronized after every trim.
- Render a preview; inspect start, middle, end and cuts, and listen to the audio before finalizing.
- Before a long render, validate a short target-resolution sample containing the actual cut/transition. A shared layout bug triggers inspection of all affected entries/exits, including adjacent cards. Central art fades over full-frame motion; lateral framing never appears as an intermediate frame. Apply the technical gate in `.agents/references/media-export-validation.md` after the visual gate.
- Para masters horizontais 16:9 do YouTube, não queime legendas no render: entregue o vídeo limpo junto com transcrição `.md` revisável e captions sincronizadas `.srt`/`.vtt` para o painel Legendas do YouTube Studio.
- Para cortes verticais Reels/Shorts, siga o padrão visual e o CTA final descritos em `.agents/references/caption-style-guide.md`.
- Edits novos usam `projects/<id>/edit.json` e `npm run long -- <id> check|transcribe|plates|captions|preview|render|qa|clean`; veja `docs/architecture/pipeline.md`. Não crie um script de render por projeto. Antes dos cortes, use `video-analysis`; para o formato do conteúdo, `manga-unboxing-editor` ou `manga-review-editor`.
