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

## Shorts

Copie `.agents/templates/shorts.example.json` para `projects/<id>/shorts.json`.

1. `npm run shorts:suggest -- --project <id> --captions <legenda do master.srt>` lista candidatos.
2. `npm run shorts -- <id> transcribe`, `prepare` e `preview` geram texto, legendas e prévia.
3. `reframe` propõe um recorte 4:3, opcional: `"crop": { "keyframes": [{ "t": 0, "x": 240 }] }`.
4. Depois da aprovação de Erick, `approval` passa a `approved` e o corte segue para `render` e `qa`.

Todos aceitam `--clip <id>`. Os comandos `shorts:from-video`, `shorts:approve`, `shorts:render` e `vertical:*` continuam disponíveis para o fluxo anterior em Remotion e para vertical nativo.

## Memória

Uma tarefa de mídia por vez, um thread por filtro e codec, limite de 1 GiB por processo do FFmpeg e parada abaixo de 25% de RAM livre. A transcrição usa um processo à parte e nunca roda durante um render. Se um comando parar por memória, feche outros programas antes de repetir.

## Testes

- `npm test`: regras de legendas, recortes e proteção de memória.
- `npm run test:pipeline`: regras do fluxo e renders sintéticos curtos.
- `npm run manifest:check`: valida os manifestos de todos os projetos presentes.
