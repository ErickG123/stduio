---
name: long-video-to-shorts
description: Analyze a supplied long video and propose contextual vertical clips for review and approval.
---

# Long video to Shorts

Use for cuts derived from a horizontal parent video. Do not use for 9:16 recordings or when no parent/transcript is supplied.

- Read `docs/CLIP_WORKFLOW.md`, `.agents/references/editorial-guidelines.md` and the source project's metadata/transcript/contact sheets.
- Read `.agents/references/editing-standard.md`: gradient layout, caption over the gradient and information panel, no loose top logo. Use `.agents/templates/release-plan.md` when cuts accompany a parent launch; pre-release CTA announces only approved dates/times, post-release CTA requires publication verification before posting.
- O painel (título, ficha, ranking) aparece só nos momentos que o assunto pede: proponha `panel` e as fichas junto com os cortes, com o motivo, para Erick aprovar tudo de uma vez. Regra em `.agents/references/editing-standard.md`. Do not fill an empty shot with a cover unrelated to the spoken topic.
- Inspect speech context and sampled real frames. Heuristic scores are suggestions, never proof that the content is compelling or visually safe.
- Propose 3–6 non-duplicate candidates when evidence supports them; include source range, hook, rationale, confidence, context dependencies and crop decision.
- Keep each clip unapproved until editorial approval is recorded in its manifest.
- Re-time captions to the exact kept source range and inspect the real start/middle/end frames before approval/render.
- Legendas dos Shorts: texto branco e pesado com sombra suave, sem tarja, até duas linhas, quebradas por frase, fade de 120 ms. Rostos, balões e título da capa ficam acima do degradê.
- O fluxo fecha o Short com o encerramento animado da marca (4,5 s). Escreva em `question` uma pergunta curta ligada ao trecho, em até duas linhas; locução apenas quando aprovada. Não inclua ligação ao vídeo completo sem aprovação explícita.
- Em `source`, use a gravação original em 4K, com os tempos dela, para o recorte não perder nitidez. O master só serve quando o trecho depende de arte montada nele.
- Shorts novos usam `projects/<id>/shorts.json` e `npm run shorts -- <id> check|transcribe|pauses|reframe|prepare|preview|render|qa [--clip <clip>]`. `npm run shorts:suggest` lista candidatos a partir da legenda do master; os tempos dele precisam ser convertidos para os da gravação. O render exige `approval: "approved"`, registrado somente depois da aprovação de Erick.
- Dê aos Shorts o mesmo tratamento dos longos: pausas e retomadas em `cuts`, momentos ligados em `parts`, capa citada em `insertions`, volume em `audio`. Detalhes em `docs/architecture/pipeline.md`.
- Junte momentos só quando tratam do mesmo assunto e a fala continua fiel ao que Erick quis dizer. Ouça cada emenda.
- Comece pela frase mais forte do trecho. Não use a intro do canal em Shorts.
- Não revele em Short o primeiro lugar de um ranking nem um spoiler sem aprovação.
