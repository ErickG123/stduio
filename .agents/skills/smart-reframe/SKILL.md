---
name: smart-reframe
description: Propose and review a horizontal crop that follows books and hands when turning 16:9 footage into Shorts.
---

# Reenquadramento para Shorts

Use quando o assunto ficaria pequeno no quadro 16:9 inteiro. O padrão continua sendo o quadro completo sobre fundo desfocado.

- Rode `npm run shorts -- <id> reframe --clip <clip>`. A proposta segue detalhe e movimento (capas, texto, mãos), não rostos.
- Abra `clips/<clip>/reframe/contact-sheet.jpg`: o retângulo vermelho é o que fica visível. Título, número do volume, lombada e dedos que mostram algo precisam caber.
- Só então copie `crop` de `proposal.json` para o corte em `shorts.json`. Edite `t` (segundos do master) e `x` (0 a 480) à mão quando a proposta errar.
- Prefira um único ponto fixo. Use movimento só quando o assunto muda de lugar, e nunca mais rápido que a proposta.
- Comparação lado a lado, coleção aberta e página dupla: mantenha o quadro inteiro, sem `crop`.
- Trecho do master com capa lateral ou card também fica sem `crop`: o recorte cortaria a arte.
- Gere `preview` depois de qualquer mudança e confira início, meio e fim.
