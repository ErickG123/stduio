# Padrões de qualidade

Procedimento para longos: [edit-review-protocol.md](edit-review-protocol.md). Comandos e checagem reutilizável: [media-export-validation.md](media-export-validation.md). O teste deve cobrir o defeito observado e todas as ocorrências do componente afetado antes de uma nova exportação completa.

- Integridade: `ffprobe` lê streams, codec, dimensões, FPS e duração; FFmpeg decodifica o conteúdo sem erro. Originais são imutáveis.
- Compatibilidade de reprodução: verificar o perfil H.264 e o formato de pixels ao longo do bitstream inteiro, incluindo entradas/saídas de overlays. `ffprobe` no início e decode FFmpeg bem-sucedido não garantem reprodução no player do Windows. Não entregar MP4 com alternância de Baseline/High/High 4:4:4 entre segmentos. Forçar `format=yuv420p` depois do último filtro, perfil/nível uniformes e FPS constante. Ao copiar/concatenar segmentos, comparar SPS/PPS e parâmetros de codec; quando houver divergência, normalizar com encode linear de memória limitada e monitorada.
- Áudio: verificar stream presente, clipping, nível, silêncio, sync e inteligibilidade por medição e escuta.
- Imagem: sem esticar; revisar crop, assunto, margem, logo, texto e legibilidade em frames do início, meio, fim e mudanças.
- Captions: validar ordem, duração, timestamps, caracteres, max linhas, spelling, contraste, posição e sincronização.
- Entrega: arquivo H.264/AAC reproduzível, aspect correto, manifesto/status/QA atualizados e pendências descritas.
- Uma ferramenta de análise ou um score heurístico não substitui revisão editorial/visual humana.
