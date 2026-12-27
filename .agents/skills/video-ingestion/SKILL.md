---
name: video-ingestion
description: Bring a new phone recording into the studio safely and create its project folder and edit manifest.
---

# Entrada de gravações

Use quando Erick entregar uma gravação nova. Não use para cortes de um master já editado.

- Confira espaço livre em C: e D: antes de copiar. A raiz das mídias é `mediaRoot` em `studio.config.json` (`D:/MangaAtlasStudio`); `MA_MEDIA_ROOT` substitui esse caminho.
- Rode `npm run ingest -- <id> "<arquivo ou pasta>"`. O comando faz os passos abaixo, sem alterar a origem, e deixa `edit.json` e `source-report.json` prontos.
- Copie a gravação para `<mediaRoot>/<projeto>/source-original.<extensão>`, sem mover nem alterar o arquivo de origem, e compare o SHA-256 das duas cópias. Cópia parcial ou hash diferente bloqueia o projeto.
- Use o ID `MA-AAAAMMDD-TEMA`. Projetos `MA-20*` são locais e ficam fora do Git.
- Registre no projeto: hash, duração, resolução, FPS, rotação, espaço de cor e streams de áudio, medidos com ffprobe.
- Crie `projects/<id>/edit.json` a partir de `.agents/templates/edit.example.json` com a duração medida e rode `npm run long -- <id> check`.
- Várias gravações: rode antes com `--list` e compare a ordem com o roteiro. Se não baterem, passe os arquivos na ordem certa no comando; não renomeie os originais de Erick. Mostre os avisos (em pé, sem áudio, resolução menor) antes de seguir.
- Na junção, os originais ficam em `originais/` e o vídeo juntado em `source-original.mov`. Tentativas repetidas da mesma cena entram todas; a escolha é feita em `cuts`.
- Vídeo vertical gravado nativamente segue `vertical-video-production`.
- Não apague a gravação do celular nem de Downloads por conta própria.
