---
name: youtube-publishing
description: Prepare accurate YouTube and Shorts metadata without publishing automatically.
---

# Publishing preparation

Use for title, description, chapters, hashtags, CTA and platform checklist preparation. Do not upload or publish without explicit authorization.

- Read `.agents/references/editorial-guidelines.md`, `.agents/references/video-formats.md` and the approved final manifest.
- Use only verified work details, dates, source links and platform URLs. Do not invent clickable links or claim a YouTube related-video link was configured offline.
- Use no more than five hashtags for Mangá Atlas.
- No longo, escreva `chapters` e `publishing` (`title`, `description`, `pinnedComment`) em `edit.json` e rode `npm run long -- <id> publishing`. Os capítulos usam tempos da gravação e saem em `publishing.md` já com cortes e intro. O YouTube exige ao menos 3, o primeiro em 0:00 e 10 s em cada.
- Preço na descrição segue a mesma regra da tela: preço de capa, com o mês da consulta.
- Em `shorts.json`, escreva os textos só com fatos ditos no vídeo:
  - YouTube (`title`, `description`): obra e tema no título, até 100 caracteres; a descrição cita a review completa quando `phase` permitir.
  - Por enquanto os Shorts são só para o YouTube (decisão de Erick, 26/12/2026). Escreva `reels` e `tiktok` apenas quando Erick pedir.
  - Reels (`reels`): a primeira frase precisa funcionar sozinha, porque o resto fica escondido; termine com uma pergunta.
  - TikTok (`tiktok`): uma ou duas frases em tom de conversa, com o nome da obra para a busca.
  - No máximo 5 hashtags por plataforma. Não escreva "link na descrição" em Reels ou TikTok.
- Record Shorts-to-parent relation and YouTube Studio related-video checklist.
- For a full-video launch, read `.agents/references/editing-standard.md` and fill `.agents/templates/release-plan.md`. Keep pre-release date/time CTA, post-release invitation and descriptions consistent; distinguish an approved editorial calendar from actual upload/scheduling. Never copy another project's dates.
- Para vídeos horizontais, inclua no checklist de entrega: subir o `.srt` revisado no painel Legendas do YouTube Studio, selecionar o idioma correto, conferir sincronização/preview e salvar. O render do vídeo permanece sem captions embutidas.
- Save metadata and pending publication status in the project; never publish from the pipeline.
- Para criar ou substituir thumbnails de vídeos horizontais, consultar `.agents/references/youtube-thumbnails.md` e preencher `.agents/templates/youtube-thumbnail-brief.md`. Entregar a imagem no padrão aprovado do canal, preservando a anterior e registrando a versão de publicação.
- For a full-video review, base copy on the actual work/volume and creator's declared series; do not relabel it automatically as imported manga or one-shot based only on the physical edition. Keep pre-release dates in teasers when approved; do not import them into the long-video description. Use the latest thumbnail and preserve its title/punctuation inside the solid black panel.
