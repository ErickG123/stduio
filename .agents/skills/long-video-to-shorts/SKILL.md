---
name: long-video-to-shorts
description: Analyze a supplied long video and propose contextual vertical clips for review and approval.
---

# Long video to Shorts

Use for cuts derived from a horizontal parent video. Do not use for 9:16 recordings or when no parent/transcript is supplied.

- Read `docs/CLIP_WORKFLOW.md`, `.agents/references/editorial-guidelines.md` and the source project's metadata/transcript/contact sheets.
- Read `.agents/references/editing-standard.md`: no loose top logo, true-frame centered title/captions/CTA with symmetric margins, compact CTA hierarchy. Use `.agents/templates/release-plan.md` when cuts accompany a parent launch; pre-release CTA announces only approved dates/times, post-release CTA requires publication verification before posting.
- When the crop reserves an upper header area, keep the full work title and a smaller topic centered throughout speech. Do not fill an empty shot with a cover unrelated to the spoken topic; preserve footage unless a relevant support asset is justified.
- Inspect speech context and sampled real frames. Heuristic scores are suggestions, never proof that the content is compelling or visually safe.
- Propose 3–6 non-duplicate candidates when evidence supports them; include source range, hook, rationale, confidence, context dependencies and crop decision.
- Keep each clip unapproved until editorial approval is recorded in its manifest.
- Re-time captions to the exact kept source range and inspect the real start/middle/end frames before approval/render.
- Em Shorts derivados de haul/coleção, reuse o padrão salvo em `.agents/references/caption-style-guide.md`: bloco branco e pesado sobre tarja escura translúcida, até duas linhas, fade de 120 ms e enquadramento seguro para capas/lombadas.
- Título e filete vermelho só entram quando houver texto fornecido/aprovado; não copie CTA ou palavras da referência visual.
- Feche Shorts com 3–4 s de CTA de engajamento para seguir `@mangaatlas`, curtir e responder uma pergunta ligada ao trecho. Use quadro final escurecido, texto branco e filete vermelho; locução apenas quando aprovada. Não inclua ligação ao vídeo completo sem aprovação explícita.
- Shorts novos usam `projects/<id>/shorts.json` e `npm run shorts -- <id> check|transcribe|pauses|reframe|prepare|preview|render|qa [--clip <clip>]`. `npm run shorts:suggest` lista candidatos a partir da legenda do master. O render exige `approval: "approved"`, registrado somente depois da aprovação de Erick.
- Dê aos Shorts o mesmo tratamento dos longos: pausas e retomadas em `cuts`, momentos ligados em `parts`, capa citada em `insertions`, volume em `audio`. Detalhes em `docs/architecture/pipeline.md`.
- Junte momentos só quando tratam do mesmo assunto e a fala continua fiel ao que Erick quis dizer. Ouça cada emenda.
- Comece pela frase mais forte do trecho. Não use a intro do canal em Shorts.
- Não revele em Short o primeiro lugar de um ranking nem um spoiler sem aprovação.
