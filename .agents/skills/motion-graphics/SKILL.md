---
name: motion-graphics
description: Create ranking, recap and comparison cards in the Mangá Atlas identity and place them in the long edit.
---

# Cards e gráficos

Use para Top 5, resumo e comparação. Para outras animações, siga `remotion-composition`.

- Copie `.agents/templates/cards.example.json` para `projects/<id>/cards.json` e coloque as capas em `projects/<id>/assets/`.
- Rode `npm run cards -- <id>`. Cada card vira `assets/card-<id>.png`, com fundo transparente. O desenho usa Pillow e quase não consome memória.
- Em `edit.json`, use `layout: "full"` e `assets: ["card-<id>.png"]`. A câmera continua inteira e em movimento por trás do card.
- Para Shorts, acrescente `"format": "vertical"` ao card e use-o em `shorts.json`. Ele fica entre o cabeçalho e as legendas.
- Antes de criar ou revisar uma animação, leia `.agents/references/motion-review.md`.
- Tempo de tela: 3 a 5 s para uma posição e 6 a 8 s para o resumo, sempre junto da fala correspondente.
- Títulos com a grafia oficial. Confira quebra de linha, capa inteira e contraste no PNG antes do render longo.
- As cores são as de `src/theme/tokens.ts`. Não crie cores novas nem estrelas ou notas que Erick não deu.
