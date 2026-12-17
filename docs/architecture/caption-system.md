# Sistema de captions

O modelo comum é `Caption` de `@remotion/captions` em milissegundos. A entrada pode ser importada SRT/VTT ou output local de whisper.cpp. Raw e reviewed são persistidos para reprocessamento. Palavras só animam quando o provedor entrega timestamps por token; frases não são divididas para simular sincronização.

`MangaAtlasCaptions` serve horizontal longo, unboxing, review, news e vertical. `createTikTokStyleCaptions()` agrupa cues alinhados em páginas; presets cuidam tipografia, duração de grupo, destaque e safe-area por plataforma. O overlay de debug é opcional.

`caption-utils.mjs` parseia/serializa pelos helpers oficiais de `@remotion/captions`, slice de cues por corte e valida duração/ordem/tamanho. Captions externas são geradas em SRT e VTT; vídeo longo tem embed desligado por padrão. Verticais exibem cues embutidas quando fornecidas.

Ver `.agents/references/caption-style-guide.md`, glossário configurável e `captions:import` para manual captions. Ver QA do projeto para revisão de sincronização e colisões visuais.
