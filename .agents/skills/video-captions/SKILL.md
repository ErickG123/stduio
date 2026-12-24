---
name: video-captions
description: Create, review, render and export accessible Mangá Atlas captions in JSON, SRT and VTT.
---

# Video captions

Use for caption generation, synchronization, visual styling, SRT/VTT, or caption review. Do not use to transcribe without audio/transcript access.

- Read `.agents/references/caption-style-guide.md` and `.agents/references/video-formats.md`.
- Read `.agents/references/editing-standard.md`; use symmetric margins for centered vertical captions and verify actual rendered glyph widths, not just character counts.
- Reuse `@remotion/captions` APIs already pinned in package.json. Prefer native caption cues for block captions and `createTikTokStyleCaptions()` for verified word-timed tokens.
- Keep provider timestamps in milliseconds; validate ordering, duration, punctuation, max two lines, Unicode, contrast and platform safe areas.
- After editorial cuts, use the same authoritative source-to-output map as video/audio. Do not repeatedly shift a previously shifted SRT by guessed offsets. Keep zero-duration ASR words in the phrase text, preserve spaces, and review retained/removed speech. Ordered cues inside the duration do not prove complete or correct captions; see `.agents/references/edit-review-protocol.md`.
- Use the glossary for exact configured correction only. Flag uncertain spans instead of guessing.
- Na revisão de nomes próprios, pesquise na internet a grafia dos personagens mencionados e confira-a em fontes oficiais da obra/editora antes de atualizar a transcrição e o SRT/VTT. Registre as URLs consultadas no projeto; não invente ou normalize nomes apenas por semelhança fonética. Em caso de dúvida, sinalize para Erick revisar.
- Quando a fala se referir ao próprio criador, grafar o nome como **Erick** (mesmo que o ASR retorne “Eric”), conforme o glossário. Preserve “Eric” se o contexto indicar outra pessoa.
- Export reviewed JSON, SRT and VTT. Render and inspect the actual caption position in every target aspect ratio.
- Escolha o modo de entrega pelo formato: 9:16 Reels/Shorts usa captions embutidas; 16:9 YouTube usa o vídeo limpo e SRT/VTT separados para o painel Legendas do Studio. A transcrição `.md` deve acompanhar a entrega horizontal.
- Para Reels/Shorts de haul ou coleção, siga o padrão em `.agents/references/caption-style-guide.md`: frases estáveis em branco e negrito sobre tarjas pretas translúcidas com padding e cantos suaves quando suportados, até duas linhas e fade de 120 ms. Não usar karaoke por padrão.
- Se houver título fornecido ou aprovado, aplicar o filete vermelho e fade curto descritos no guia; conferir safe areas e se a caixa não encobre livros, mãos ou capas.
- Em derivados com topo reservado, seguir o cabeçalho persistente do guia: nome completo da obra e tema menor, centralizados; não adaptar a transcrição da fala só para trocar um apelido por um título.
- Planeje o CTA de engajamento no encerramento dos Reels/Shorts: reserve 3–4 s pós-fala para seguir `@mangaatlas`, curtir e responder uma pergunta ligada ao vídeo. Use quadro final escurecido/card simples com texto branco e filete vermelho. Deixe sem áudio se não houver locução aprovada; chamadas para vídeo longo exigem aprovação explícita.
