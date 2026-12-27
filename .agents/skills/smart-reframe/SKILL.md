---
name: smart-reframe
description: Propose and review a horizontal crop that follows books and hands when turning 16:9 footage into Shorts.
---

# Reenquadramento para Shorts

Todo Short mostra um recorte vertical da câmera, com a altura inteira do quadro. Sem `crop`, ele fica no centro; use este passo para seguir o livro.

- Rode `npm run shorts -- <id> reframe --clip <clip>`. A proposta segue detalhe e movimento (capas, texto, mãos), não rostos.
- Abra `clips/<clip>/reframe/contact-sheet.jpg`: o retângulo vermelho é o que fica visível quando o painel sai e o vídeo cresce. Título, número do volume, lombada e dedos que mostram algo precisam caber. O quinto de baixo do quadro escurece no degradê.
- Só então copie `crop` de `proposal.json` para o corte em `shorts.json`. Edite `t` (segundos do arquivo em `source`) e `x` (0 a 1023; o recorte tem 897 de largura) à mão quando a proposta errar.
- Prefira um único ponto fixo. Use movimento só quando o assunto muda de lugar, e nunca mais rápido que a proposta.
- Comparação lado a lado, coleção aberta e página dupla: use `"crop": "wide"`, que mantém o quadro inteiro.
- Trecho do master com capa lateral ou card também usa `"crop": "wide"`: o recorte cortaria a arte.
- Gere `preview` depois de qualquer mudança e confira início, meio e fim.
