# Guia de captions

- Branco, sans-serif pesada e legível, borda/sombra escura, no máximo duas linhas por bloco.
- Vermelho destaca palavras selecionadas; amarelo é ênfase rara e editorial.
- Collection/Unboxing e long form usam bloco estável e discreto. Shorts/News podem usar grupo de palavras sincronizadas quando houver timestamps por palavra confiáveis.
- **Shorts do fluxo único (`npm run shorts`):** texto branco de 58 px, sem tarja, com sombra suave, centro em y 1306 (y 1566 quando o painel não está na tela), até duas linhas, quebradas por frase, fade de 120 ms. Layout em `editing-standard.md`.
- **Vertical gravado nativamente:** texto branco em sans-serif pesada sobre tarja preta translúcida com respiro, até duas linhas, fade de 120 ms. Ajustar a posição à safe area e ao conteúdo em quadro.
- Nos Shorts, obra e tema aparecem no painel, abaixo da legenda, só nos momentos escolhidos. Não trocar o nome da obra por um apelido. Não colocar logo solta; preservar capas, lombadas e mãos.
- **Encerramento:** os Shorts do fluxo único fecham com a peça animada da marca (4,5 s): curta, comente e inscreva-se, com uma pergunta ligada ao conteúdo. No vertical nativo, quadro final escurecido de 3 a 4 s, com texto branco grande e sem áudio quando não houver locução aprovada.
- O CTA de engajamento orienta interação com o perfil e a publicação. Link ou chamada para um vídeo longo relacionado continua dependendo de aprovação explícita.
- Proponha uma pergunta de comentário específica ao conteúdo e deixe a redação do CTA visível para revisão editorial antes da publicação.
- Centralizar captions com margens laterais iguais, de 150 px em 1080×1920; usar a maior margem exigida pela UI nos dois lados. Conferir largura de glifos com fonte/peso reais. Texto não pode vazar da tarja quando houver uma.
- Antes da estreia usar data/hora aprovadas; depois, chamada para assistir à review. Detalhes em `.agents/references/editing-standard.md`.
- Referências visuais aprovadas orientam apenas tratamento visual. Não importar falas, nomes, imagens, músicas, identificadores ou chamadas para ação da referência sem autorização explícita.
- Não derive tempo de palavra a partir da duração de uma frase. Sem alinhamento por palavra, use captions por frase.
- Não cubra rosto, livro ou texto de capa. Quebre em locuções naturais e limite o tamanho conforme preset.
- Confira acentos e grafia do glossário editorial em `src/features/captions/config/glossary.json`.
- Revise nomes de personagens citados com pesquisa na internet antes de fechar a transcrição e os sidecars. Priorize fontes oficiais da obra/editora, registre os links e a grafia confirmada nas notas/fontes do projeto e deixe nomes sem confirmação marcados para revisão. Ao padronizar a transcrição do próprio criador, use **Erick**; corrija “Eric” apenas quando a fala se refere a ele.
- SRT e VTT são exportações revisáveis; a versão embutida deve ser desativada se houver legendas externas para evitar duplicação.
- Para vídeos horizontais 16:9 destinados ao YouTube, preparar transcrição revisável e captions SRT/VTT externas para o painel Legendas do YouTube Studio. Não queimar essas captions no vídeo editado.
