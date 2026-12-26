# Fluxo único de vídeos

Os vídeos longos e os Shorts são descritos em JSON e produzidos pelos mesmos comandos. Projetos antigos continuam com seus manifestos; não é preciso convertê-los.

## Onde ficam as coisas

- `studio.config.json`: `mediaRoot`, a raiz das mídias. Hoje, `D:/MangaAtlasStudio`.
- `<mediaRoot>/<projeto>/`: gravação original, vídeos finais e `work/`, com trechos reaproveitados entre versões.
- `projects/<projeto>/`: `edit.json`, `shorts.json`, `cards.json`, `assets/`, transcrições, legendas e `qa/`.

## Vídeo longo

Copie `.agents/templates/edit.example.json` para `projects/<id>/edit.json`.

| Passo | Comando |
|---|---|
| Validar | `npm run long -- <id> check` |
| Transcrever | `npm run long -- <id> transcribe` |
| Propor cortes | `npm run analyze -- <id>` |
| Gerar cards | `npm run cards -- <id>` |
| Ver enquadramentos | `npm run long -- <id> plates` e `preview` |
| Legendas externas | `npm run long -- <id> captions` |
| Renderizar | `npm run long -- <id> render` |
| Validar o arquivo | `npm run long -- <id> qa` |
| Liberar trechos sem uso | `npm run long -- <id> clean` |

Todos os tempos de `edit.json` são da gravação original. Para revisar, aumente `version`: só os trechos alterados são renderizados de novo. Nenhum comando sobrescreve um vídeo pronto.

`layout` aceita `rail` (capa ao lado), `center` (imagem sobre a câmera) e `full` (PNG transparente de 1920x1080). Em `audio`, use `gainDb` ou `targetLufs`, nunca os dois.

## Intro e tela final

`npm run brand` gera `<mediaRoot>/_marca/intro.mp4` (5 s) e `tela-final.mp4` (15 s). Só é preciso repetir quando o desenho mudar (`src/compositions/ChannelIntro.tsx` e `ChannelEndScreen.tsx`). A logo dessas peças é a versão em vetor de `src/components/MangaAtlasLogo.tsx`.

A intro mostra capas e artes oficiais, guardadas fora do Git em `<mediaRoot>/_marca/capas/` com a origem em `fontes.json`. São obras de terceiros: há risco de reivindicação de direitos no YouTube. A música é de 魔王魂 e fica em `public/audio/private/`, com a licença em `intro-musica.md`; o arquivo não pode ser redistribuído.

Em `edit.json`, `"intro": true` coloca a intro antes do conteúdo e `"endScreen": true` acrescenta a tela final depois dele. As legendas já saem deslocadas pela intro. Os tempos de `edit.json` continuam sendo os da gravação original.

No YouTube Studio, em Editor > Tela final, use os últimos 15 s: um elemento de vídeo sobre cada quadro e o elemento de inscrição sobre o logo circular. O YouTube exige vídeo de pelo menos 25 s e não mostra a tela final em vídeos marcados como conteúdo para crianças.

## Shorts

Copie `.agents/templates/shorts.example.json` para `projects/<id>/shorts.json`.

1. `npm run shorts:suggest -- --project <id> --captions <legenda do master.srt>` lista candidatos.
2. `npm run shorts -- <id> transcribe`, `pauses` e `preview` geram texto, propostas de corte, legendas e prévia.
3. `reframe` propõe um recorte 4:3, opcional: `"crop": { "keyframes": [{ "t": 15.7, "x": 240 }] }`.
4. Depois da aprovação de Erick, `approval` passa a `approved` e o corte segue para `render` e `qa`.

Os Shorts recebem o mesmo tratamento dos longos, adaptado para 9:16. Todos os tempos, inclusive os de `crop` e `corrections`, são segundos do master.

| Recurso | Como usar |
|---|---|
| Tirar pausas | `pauses` propõe trechos; copie os aprovados para `cuts`, com `reason`. Mantenha `"pause": true` quando nenhuma fala sai |
| Juntar momentos | troque `sourceIn`/`sourceOut` por `parts`, na ordem em que devem aparecer |
| Artes e cards | `insertions` com `layout` `center` (capa sobre a câmera) ou `full` (card de `cards.json` com `"format": "vertical"`) |
| Correção na tela | `notes`, como no longo |
| Volume | `audio.targetLufs` aplica um ganho fixo, limitado pelo pico, só se a diferença passar de 1 LU |
| Textos | `title` e `description` são do YouTube; `reels` e `tiktok` têm textos próprios. Saem em `clips/<id>/publishing.md` |

A lateral dos longos não existe em 9:16. Os Shorts não usam a intro nem a tela final do canal: começam direto no assunto e terminam no encerramento de 4 s. A prévia renderiza os trechos em qualidade final, e o render os reaproveita.

Todos aceitam `--clip <id>`. Os comandos `shorts:from-video`, `shorts:approve`, `shorts:render` e `vertical:*` continuam disponíveis para o fluxo anterior em Remotion e para vertical nativo.

## Memória

Uma tarefa de mídia por vez, um thread por filtro e codec, limite de 1 GiB por processo do FFmpeg e parada abaixo de 25% de RAM livre. A transcrição usa um processo à parte e nunca roda durante um render. Se um comando parar por memória, feche outros programas antes de repetir.

## Testes

- `npm test`: regras de legendas, recortes e proteção de memória.
- `npm run test:pipeline`: regras do fluxo e renders sintéticos curtos.
- `npm run manifest:check`: valida os manifestos de todos os projetos presentes.
