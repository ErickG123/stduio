---
name: video-ingestion
description: Bring a new phone recording into the studio safely and create its project folder and edit manifest.
---

# Entrada de gravações

Use quando Erick entregar uma gravação nova. Não use para cortes de um master já editado.

- Confira espaço livre em C: e D: antes de copiar. A raiz das mídias é `mediaRoot` em `studio.config.json` (`D:/MangaAtlasStudio`); `MA_MEDIA_ROOT` substitui esse caminho.
- Copie a gravação para `<mediaRoot>/<projeto>/source-original.mp4`, sem mover nem alterar o arquivo de origem, e compare o SHA-256 das duas cópias. Cópia parcial ou hash diferente bloqueia o projeto.
- Use o ID `MA-AAAAMMDD-TEMA`. Projetos `MA-20*` são locais e ficam fora do Git.
- Registre no projeto: hash, duração, resolução, FPS, rotação, espaço de cor e streams de áudio, medidos com ffprobe.
- Crie `projects/<id>/edit.json` a partir de `.agents/templates/edit.example.json` com a duração medida e rode `npm run long -- <id> check`.
- Vídeo vertical gravado nativamente segue `vertical-video-production`.
- Não apague a gravação do celular nem de Downloads por conta própria.
