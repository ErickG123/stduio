---
name: video-analysis
description: Find long pauses, restarted sentences, scene changes and still moments in a recording and propose cuts for review.
---

# Análise da gravação

Use antes de montar cortes de um vídeo longo. A análise só propõe; quem decide o corte é a revisão de fala e imagem.

- Rode `npm run long -- <id> transcribe` e depois `npm run analyze -- <id>`, um de cada vez e com pelo menos 25% da RAM livre.
- Leia `projects/<id>/qa/analysis.md`. `proposed-cuts.json` traz as pausas; retomadas de fala aparecem com o texto que sai e o que continua.
- Copie para `edit.json` somente os cortes conferidos, com `reason`. Preserve o respiro proposto de 250 ms, a primeira e a última palavra.
- “Um”, “é”, “aí” e “tipo” fazem parte do português: nunca corte por lista de vícios de linguagem.
- Silêncio pode ser intencional: folhear, mostrar capa, lombada ou acabamento. Compare com a imagem antes de cortar.
- O ASR pode juntar repetições. Quando Erick apontar uma retomada ausente, siga `.agents/references/edit-review-protocol.md`.
- Trechos longos com imagem parada pedem avaliação, não corte: veja “Trechos lentos” em `.agents/references/motion-review.md`.
- Mudanças visuais e trechos parados são amostras de um quadro por segundo; servem para achar o ponto, não para definir o frame do corte.
