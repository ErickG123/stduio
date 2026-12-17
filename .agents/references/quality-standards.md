# Padrões de qualidade

- Integridade: `ffprobe` lê streams, codec, dimensões, FPS e duração; FFmpeg decodifica o conteúdo sem erro. Originais são imutáveis.
- Áudio: verificar stream presente, clipping, nível, silêncio, sync e inteligibilidade por medição e escuta.
- Imagem: sem esticar; revisar crop, assunto, margem, logo, texto e legibilidade em frames do início, meio, fim e mudanças.
- Captions: validar ordem, duração, timestamps, caracteres, max linhas, spelling, contraste, posição e sincronização.
- Entrega: arquivo H.264/AAC reproduzível, aspect correto, manifesto/status/QA atualizados e pendências descritas.
- Uma ferramenta de análise ou um score heurístico não substitui revisão editorial/visual humana.
