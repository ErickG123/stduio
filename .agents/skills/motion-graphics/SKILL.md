---
name: motion-graphics
description: Create ranking, recap, comparison and manga data cards (price, publisher, release) in the Mangá Atlas identity and place them in the long edit.
---

# Cards e gráficos

Use para Top 5, resumo, comparação e ficha do mangá. Para outras animações, siga `remotion-composition`.

- Copie `.agents/templates/cards.example.json` para `projects/<id>/cards.json` e coloque as capas em `projects/<id>/assets/`.
- Rode `npm run cards -- <id>`. Cada card vira `assets/card-<id>.png`, com fundo transparente. O desenho usa Pillow e quase não consome memória.
- Em `edit.json`, use `layout: "full"` e `assets: ["card-<id>.png"]`. A câmera continua inteira e em movimento por trás do card.
- Para Shorts, acrescente `"format": "vertical"` ao card e use-o em `shorts.json` com `layout: "full"`. Ele abre o painel sob a legenda, que some quando o card termina; use-o só enquanto a fala trata daquilo. A capa aparece só na ficha. No resumo (`recap`), use nomes curtos: cada título cabe em uma linha.
- Ficha do mangá: `"type": "info"`, com até 6 `fields`. Cada um tem `label`, `value`, `source` e `checkedAt`; sem fonte e data, o comando recusa. `position` é opcional e mostra o número do ranking.
  - Sem `format`: canto inferior esquerdo, com `layout: "full"`.
  - `"format": "rail"`: até 5 dados junto da capa na barra lateral, com `layout: "rail"` e `label` na inserção. Prefira quando a câmera mostra o livro de perto.
  - `"format": "vertical"`: para Shorts, com até 3 dados. Rótulos curtos, como `Vol. 10`; autor em `item.detail`.
  - Não coloque uma correção (`notes`) enquanto a ficha do canto estiver na tela: os textos se encostam.
- Antes de criar ou revisar uma animação, leia `.agents/references/motion-review.md`.
- No Short, `cover` em `shorts.json` e `item.cover` na ficha precisam ser a mesma capa: assim ela não pisca na troca.
- Tempo de tela: 3 a 5 s para uma posição e 6 a 8 s para o resumo ou a ficha, sempre junto da fala correspondente.
- Títulos com a grafia oficial. Confira quebra de linha, capa inteira e contraste no PNG antes do render longo.
- As cores são as de `src/theme/tokens.ts`. Não crie cores novas nem estrelas ou notas que Erick não deu.
