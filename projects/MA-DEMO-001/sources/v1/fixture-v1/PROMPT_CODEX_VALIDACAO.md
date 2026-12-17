# Prompt de QA para Codex — Mangá Atlas Studio

Leia primeiro `AGENTS.md` e as skills em `.agents/`. Estou fornecendo um pacote de **fixtures audiovisuais de teste**. Eles não são vídeos reais para publicar.

1. Audite o projeto Remotion atual (templates, ffmpeg, transcrição, legendas, extração de cortes, intro, tela final, publicação, testes). Não assuma que tudo já está concluído.
2. Registre uma produção de QA `MA-DEMO-001`, usando o arquivo `01_fonte_horizontal_16x9.mp4` como fonte 16:9; registre `03_vertical_original_9x16_fonte.mp4` como produção vertical nativa, independente.
3. Analise o arquivo de origem com FFprobe, transcreva o áudio com o provedor disponível e confronte a transcrição com `docs/texto_narracao.md`. Não use o roteiro como prova de que houve ASR. É voz sintética.
4. Identifique os segmentos Yuru Camp/coleção pelos sinais realmente disponíveis. Compare os timestamps sugeridos no manifesto e gere 2 a 3 candidatos de corte, explicando gancho, contexto, duração, confiança e motivo editorial.
5. Gere pelo menos um Short 9:16 derivado do horizontal: reenquadramento que acompanhe os livros, títulos, CTA para vídeo completo e legendas sincronizadas. Compare com `02_corte_derivado_9x16_legendas.mp4`, que é apenas uma referência técnica, não uma meta de qualidade visual perfeita.
6. Edite o nativo 9:16 aplicando transcrição, legendas dinâmicas, revisão de nomes próprios e ajustes de áudio. Compare com `04_vertical_original_9x16_legendado.mp4`.
7. Aplique uma intro e uma tela final no vídeo horizontal com as composições reais do projeto. Os vídeos 05 e 06 são placeholders: substitua pela identidade de produção existente quando disponível.
8. Gere captions SRT e VTT; salve manifestos de origem dos cortes, descrição/título para Shorts, Reels e TikTok, e um registro de qualidade.
9. Inspecione frames em momentos representativos, teste estabilidade do crop, ausência de elementos cortados, legibilidade das legendas, posições seguras na interface e sincronização com a fala. Revise todos os problemas e re-renderize.
10. Valide H.264/AAC, orientação, FPS, duração, áudio, transcrições e presença dos arquivos. Não publique nada e não faça commit automático.
11. Gere `docs/reports/MA-DEMO-001-validation.md` com o que realmente funcionou, o que falhou, saídas renderizadas, métricas e pendências.

Critérios de aprovação: o workflow deve funcionar a partir das fontes e produzir cortes novos, além de vídeo vertical nativo; não basta reproduzir os MP4s de referência. Nunca declare transcrição ou extração inteligente concluída se estiver utilizando apenas timestamps roteirizados.
