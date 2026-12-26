---
name: video-transcription
description: Produce reusable Portuguese transcripts with timestamps using a configured local Whisper model or imported transcript.
---

# Video transcription

Use when speech needs transcript or caption timing. Do not use when there is no speech, no audio, or when the user asks only for visual analysis.

- Read `.agents/references/editorial-guidelines.md` and `.agents/references/caption-style-guide.md`.
- Use the local faster-whisper flow (`small`, int8, CPU, Portuguese) through `npm run long -- <id> transcribe` or `npm run shorts -- <id> transcribe`. Never run it during a render. `whisper-cli` with `MA_WHISPER_MODEL` remains only in the older `shorts:from-video` importer. The Remotion plugin's GPU Whisper is not used here. Never call a paid API unless the user configured and authorized it.
- Preserve raw output. Write normalized and reviewed transcripts separately, with timestamps and confidence where the provider supplies them.
- Apply only explicit glossary aliases; do not substitute words based on rough similarity. Flag uncertainty for review.
- Antes de fechar a transcrição revisada e as legendas, identifique nomes próprios de personagens citados e pesquise a grafia oficial da obra na internet. Priorize páginas oficiais da editora, da obra ou do titular; registre links e formas confirmadas nas notas/fontes do projeto. Se fontes confiáveis divergirem ou não confirmarem o nome, mantenha o trecho sinalizado e peça revisão em vez de adivinhar.
- Ao transcrever o nome do criador, padronize como **Erick** quando ele estiver falando de si mesmo, inclusive se o ASR reconhecer “Eric”. Não aplique essa correção a outra pessoa chamada Eric sem contexto que confirme ser o criador.
- Preserve word timestamps when available. Never fabricate per-word timing from sentence captions.
- When the creator reports a retake missing from ASR, follow `.agents/references/edit-review-protocol.md`: retranscribe only that short window, inspect both attempts and keep the correct continuation. Long ASR can collapse repetitions; do not use it to overrule the supplied correction or cut the whole lead-in.
- Preserve spaces, punctuation and words with zero-length ASR timestamps in the surrounding text; flag uncertain timing rather than deleting the word. Map cues once from the authoritative edit timeline and review completeness after trims.
- Em projetos horizontais 16:9 para YouTube, entregue uma transcrição legível `.md` e legendas sincronizadas `.srt`/`.vtt` fora do vídeo; a edição não recebe legendas queimadas. Deixe os arquivos prontos para inserção posterior no painel Legendas do YouTube Studio.
