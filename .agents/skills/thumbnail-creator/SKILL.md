---
name: thumbnail-creator
description: Build and check a YouTube thumbnail in the approved Mangá Atlas layout from real photos.
---

# Thumbnails

Use para criar ou corrigir thumbnails horizontais.

- Siga `.agents/references/youtube-thumbnails.md` e preencha `.agents/templates/youtube-thumbnail-brief.md`.
- Escolha na gravação um quadro nítido, com capas legíveis e sem mão cobrindo o título. `qa/analysis.md` lista os trechos parados.
- Título aprovado por Erick, logo circular original e foto real. Preencha `projects/<id>/thumbnail.json` (modelo em `.agents/templates/thumbnail.example.json`) e rode `npm run thumbnail -- <id>`. Não gere letras nem capas com IA.
- Entregue 1280×720 em JPG e PNG e confira também em 320×180: obra reconhecível, texto legível e 12 px de respiro antes da foto.
- Em Top 5, use `"style": "ranking"` e `hidden`, que cobre o livro do primeiro lugar. Não revele o primeiro lugar sem aprovação. Em mangá × anime, use só imagens com uso verificado.
- Preserve a versão anterior. A troca no YouTube é feita por Erick.
