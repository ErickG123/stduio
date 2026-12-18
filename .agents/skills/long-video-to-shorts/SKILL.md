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
- Em Shorts derivados de haul/coleção, reuse o padrão salvo em `.agents/references/caption-style-guide.md`: bloco branco e pesado sobre tarja escura translúcida, até duas linhas, fade de 120 ms e enquadramento seguro para capas/lombadas.
- Título e filete vermelho só entram quando houver texto fornecido/aprovado; não copie CTA ou palavras da referência visual.
- Feche Shorts com 3–4 s de CTA de engajamento para seguir `@mangaatlas`, curtir e responder uma pergunta ligada ao trecho. Use quadro final escurecido, texto branco e filete vermelho; locução apenas quando aprovada. Não inclua ligação ao vídeo completo sem aprovação explícita.
