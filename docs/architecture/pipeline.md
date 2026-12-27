# Fluxo único de vídeos

Os vídeos longos e os Shorts são descritos em JSON e produzidos pelos mesmos comandos. Projetos antigos continuam com seus manifestos; não é preciso convertê-los.

## Onde ficam as coisas

- `studio.config.json`: `mediaRoot`, a raiz das mídias. Hoje, `D:/MangaAtlasStudio`.
- `<mediaRoot>/<projeto>/`: gravação original, vídeos finais e `work/`, com trechos reaproveitados entre versões.
- `projects/<projeto>/`: `edit.json`, `shorts.json`, `cards.json`, `assets/`, transcrições, legendas e `qa/`.

## Vídeo longo

`npm run ingest -- MA-AAAAMMDD-TEMA "C:\caminho\gravação.mp4"` copia a gravação, confere a cópia e cria `projects/<id>/edit.json`. Os campos estão em `.agents/templates/edit.example.json`.

Se a gravação veio em vários arquivos, passe a pasta: `npm run ingest -- MA-ID "C:\caminho\pasta" --list` mostra a ordem, o tempo de início de cada clipe e os avisos, sem copiar nada. Sem `--list`, o comando copia os originais para `<mediaRoot>/<projeto>/originais/` e monta `source-original.mov`, uma cena depois da outra.

- **Ordem:** pelo nome do arquivo. Use `01`, `02`, `03` para seguir o roteiro; os nomes do celular já saem na ordem de gravação. Também é possível escrever os arquivos na ordem desejada no comando.
- **Uniformização:** tudo vira 1920x1080, 30 quadros por segundo e som em 48 kHz, sem esticar. Celular girado é corrigido. Clipe gravado em pé entra inteiro, com faixas escuras. Clipe sem áudio entra com silêncio.
- **HDR:** não é aceito na junção; grave com HDR desligado.
- **Tempos:** `source-report.json` lista onde cada clipe começa. São esses os tempos usados em `edit.json`.
- Se o comando parar no meio, repita-o igual: ele reaproveita o que já ficou pronto. Reserve cerca do tempo da gravação para clipes em 4K.

| Passo | Comando |
|---|---|
| Trazer a gravação | `npm run ingest -- <id> "<arquivo>"` |
| Validar | `npm run long -- <id> check` |
| Transcrever | `npm run long -- <id> transcribe` |
| Propor cortes | `npm run analyze -- <id>` |
| Analisar e ouvir a voz tratada | `npm run long -- <id> audio` |
| Gerar cards | `npm run cards -- <id>` |
| Ver enquadramentos | `npm run long -- <id> plates` e `preview` |
| Legendas externas | `npm run long -- <id> captions` |
| Renderizar | `npm run long -- <id> render` |
| Validar o arquivo | `npm run long -- <id> qa` |
| Título, descrição e capítulos | `npm run long -- <id> publishing` |
| Liberar trechos sem uso | `npm run long -- <id> clean` |

Todos os tempos de `edit.json` são da gravação original. Para revisar, aumente `version`: só os trechos alterados são renderizados de novo. Nenhum comando sobrescreve um vídeo pronto.

`layout` aceita `rail` (capa ao lado), `center` (imagem sobre a câmera) e `full` (PNG transparente de 1920x1080). `notes` escreve a correção de uma fala na tela. Em `audio`, o padrão que o `ingest` já escreve vale para todo vídeo; ver "Áudio".

`npm run cards` também faz a ficha do mangá (preço, editora, lançamento, volumes), com fonte e data obrigatórias em cada valor. Medidas, tempos e regras de preço estão em `.agents/references/editing-standard.md`.

`chapters` e `publishing` são opcionais até a entrega. Os capítulos usam tempos da gravação e saem em `publishing.md` nos tempos do vídeo final.

## Áudio

Vale para longos e Shorts: `"audio": { "targetLufs": -14, "truePeakDbtp": -1.5, "limiter": true, "leveling": true }`.

1. O `ingest` mede a gravação, lista os trechos em que a voz baixa e avisa se ela estiver baixa demais. Com vários clipes, iguala a fala entre eles.
2. `audio` trata só a voz já cortada e deixa `voz.md`, `voz-antes.wav` e `voz-depois.wav` para ouvir: em `qa/<versão>/` nos longos e em `clips/<corte>/audio/` nos Shorts. O render repete o mesmo tratamento.
3. O `qa` mede de novo o arquivo exportado e aponta trechos que ainda ficaram baixos.

`leveling` sobe os trechos baixos; `limiter` segura os picos. Redução de ruído e correção de timbre entram sozinhas, leves, só quando a análise pede. A música da intro, da tela final e do encerramento é ajustada para ficar abaixo da voz. O código está em `scripts/pipeline/voice.py`. Projetos antigos com `gainDb` continuam iguais. Se `source` for um master já tratado, tire o bloco `audio`, para não tratar duas vezes.

## Intro e tela final

`npm run brand` gera `<mediaRoot>/_marca/intro.mp4` (5 s), `tela-final.mp4` (15 s) e `encerramento-short.mp4` (4,5 s). Para uma só: `npm run brand -- short`. Só é preciso repetir quando o desenho mudar (`src/compositions/ChannelIntro.tsx` e `ChannelEndScreen.tsx`, `ShortClosing.tsx`). A logo dessas peças é a versão em vetor de `src/components/MangaAtlasLogo.tsx`.

A intro mostra capas e artes oficiais, guardadas fora do Git em `<mediaRoot>/_marca/capas/` com a origem em `fontes.json`. São obras de terceiros: há risco de reivindicação de direitos no YouTube. A música é de 魔王魂 e fica em `public/audio/private/`, com a licença em `intro-musica.md`; o arquivo não pode ser redistribuído.

Em `edit.json`, `"intro": true` coloca a intro antes do conteúdo e `"endScreen": true` acrescenta a tela final depois dele. Com `"introAt": 25.4`, o vídeo começa pelo gancho e a intro entra nesse instante da gravação; escolha uma pausa entre frases. As legendas já saem deslocadas pela intro. Os tempos de `edit.json` continuam sendo os da gravação original.

No YouTube Studio, em Editor > Tela final, use os últimos 15 s: um elemento de vídeo sobre cada quadro e o elemento de inscrição sobre o logo circular. O YouTube exige vídeo de pelo menos 25 s e não mostra a tela final em vídeos marcados como conteúdo para crianças.

## Shorts

Copie `.agents/templates/shorts.example.json` para `projects/<id>/shorts.json`.

1. `npm run shorts:suggest -- --project <id> --captions <legenda do master.srt>` lista candidatos, com tempos do master. Ache o mesmo trecho na transcrição da gravação antes de preencher `sourceIn` e `sourceOut`.
2. `npm run shorts -- <id> transcribe`, `pauses` e `preview` geram texto, propostas de corte, legendas e prévia.
3. `reframe` propõe o recorte vertical que segue o livro: `"crop": { "keyframes": [{ "t": 15.7, "x": 240 }] }`, com `x` de 0 a 1023. Sem `crop`, o recorte é central; `"crop": "wide"` mostra o quadro inteiro.
4. Depois da aprovação de Erick, `approval` passa a `approved` e o corte segue para `render` e `qa`.

Os Shorts recebem o mesmo tratamento dos longos, adaptado para 9:16. Todos os tempos, inclusive os de `crop` e `corrections`, são segundos do arquivo em `source`, de preferência a gravação original.

| Recurso | Como usar |
|---|---|
| Tirar pausas | `pauses` propõe trechos; copie os aprovados para `cuts`, com `reason`. Mantenha `"pause": true` quando nenhuma fala sai |
| Juntar momentos | troque `sourceIn`/`sourceOut` por `parts`, na ordem em que devem aparecer |
| Artes e cards | `insertions` com `layout` `center` (capa sobre a câmera) ou `full` (card de `cards.json` com `"format": "vertical"`) |
| Correção na tela | `notes`, como no longo |
| Painel | `panel` lista os momentos do título: `{ "id", "sourceIn", "sourceOut", "reason" }`. Sem o campo, ele fica nos 4 primeiros segundos; `[]` tira o título. Fichas e cards `full` abrem o painel sozinhos |
| Volume | igual ao dos longos; ver "Áudio" |
| Textos | `title` e `description` são do YouTube; os Shorts são feitos para o YouTube. `reels` e `tiktok` são opcionais. Saem em `clips/<id>/publishing.md` |

O vídeo ocupa a parte de cima e escurece em degradê até a legenda; embaixo dela, um painel mostra obra, ficha ou card só nos momentos escolhidos. Sem o painel, vídeo e legenda descem e a imagem aparece mais. `cover` na raiz do arquivo é a capa mostrada ao lado do título. Medidas em `.agents/references/editing-standard.md`. A lateral dos longos não existe em 9:16. Os Shorts não usam a intro nem a tela final do canal: começam direto no assunto e terminam no encerramento animado de 4,5 s, com um trecho baixo da música da intro, sobre o qual o fluxo escreve a pergunta do Short. A prévia renderiza os trechos em qualidade final, e o render os reaproveita.

Todos aceitam `--clip <id>`. Os comandos `shorts:from-video`, `shorts:approve`, `shorts:render` e `vertical:*` continuam disponíveis para o fluxo anterior em Remotion e para vertical nativo.

## Qualidade do render

Vale para todo Short e todo vídeo longo. O `qa` recusa o arquivo que ficar abaixo.

- **Fonte:** partir da gravação original. Em Shorts, `source` aponta para o arquivo da câmera em 4K, não para o master em 1080p, e os tempos são os da gravação. Usar o master só quando o trecho depende de arte já montada nele. O fluxo avisa quando a fonte é pequena. Se a gravação veio em vários clipes, o arquivo juntado tem 1080p: aponte `source` para o clipe em `originais/`.
- **Imagem:** 1080x1920 ou 1920x1080, 30 quadros por segundo constantes, H.264 High, CRF 16, 2 quadros B, GOP fechado de meio segundo, BT.709. Fica perto de 20 Mb/s; o YouTube sugere 8 para 1080p e recodifica tudo ([recomendação](https://support.google.com/youtube/answer/1722171)).
- **Som:** AAC 48 kHz estéreo a 320 kb/s.
- **Conferência (`quality.json`):** compara quadros do arquivo com os mesmos quadros montados sem compressão (nitidez e cor) e procura quadros repetidos. Nos Shorts, `captions.json` compara a legenda com uma nova transcrição do arquivo pronto; as diferenças são para conferir de ouvido.
- **Memória:** se o render parar por falta de RAM, fechar programas. Não reduzir a qualidade para caber.
- **Cópia para o celular:** a versão enviada na conversa é mais comprimida. Publicar sempre o arquivo do disco D.

## Memória

Uma tarefa de mídia por vez, um thread por filtro e codec, limite de 1 GiB por processo do FFmpeg e parada abaixo de 25% de RAM livre. A transcrição usa um processo à parte e nunca roda durante um render. Se um comando parar por memória, feche outros programas antes de repetir.

## Testes

- `npm test`: regras de legendas, recortes e proteção de memória.
- `npm run test:pipeline`: regras do fluxo e renders sintéticos curtos.
- `npm run manifest:check`: valida os manifestos de todos os projetos presentes.
