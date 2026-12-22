# Guia de captions

- Branco, sans-serif pesada e legível, borda/sombra escura, no máximo duas linhas por bloco.
- Vermelho destaca palavras selecionadas; amarelo é ênfase rara e editorial.
- Collection/Unboxing e long form usam bloco estável e discreto. Shorts/News podem usar grupo de palavras sincronizadas quando houver timestamps por palavra confiáveis.
- **Padrão Mangá Atlas para Reels/Shorts de haul e coleção:** texto branco em sans-serif pesada, sobre tarja preta translúcida com respiro; usar cantos suaves quando o renderizador permitir. Manter frases naturais em até duas linhas. Aplicar fade curto de 120 ms na entrada e saída, sem animação palavra a palavra por padrão. Ajustar posição à safe area e ao conteúdo físico em quadro.
- Em derivados com espaço superior reservado, manter o cabeçalho centralizado durante a fala: nome completo da obra em branco pesado, filete vermelho horizontal curto e tema menor abaixo, com fade de cerca de 220 ms. Não trocar o nome da obra por um apelido nesses campos. Abertura breve de 3–4 s é alternativa conforme o enquadramento. Usar margens simétricas e não colocar logo solta acima; preservar capas, lombadas e mãos.
- **Padrão de encerramento Reels/Shorts:** reservar um pós-roll de 3–4 s depois da despedida para um CTA de engajamento — seguir `@mangaatlas`, curtir e comentar com uma pergunta ligada ao conteúdo. Usar quadro final ou card escurecido, texto branco em negrito, filete vermelho e fade curto; deixar o áudio em silêncio durante o card quando não houver locução aprovada.
- O CTA de engajamento orienta interação com o perfil e a publicação. Link ou chamada para um vídeo longo relacionado continua dependendo de aprovação explícita.
- Proponha uma pergunta de comentário específica ao conteúdo e deixe a redação do CTA visível para revisão editorial antes da publicação.
- Centralizar captions com margens laterais iguais; usar a maior margem exigida pela UI nos dois lados. Conferir largura de glifos com fonte/peso reais, padding e até duas linhas; texto não pode vazar da tarja. A revisão atual usa 44 px e margens de 150 px em 1080×1920.
- No CTA, integrar logo pequena e identificador em uma linha, chamada principal maior e pergunta/engajamento menores. Antes da estreia usar data/hora aprovadas; depois, chamada para assistir à review. Detalhes em `.agents/references/editing-standard.md`.
- Referências visuais aprovadas orientam apenas tratamento visual. Não importar falas, nomes, imagens, músicas, identificadores ou chamadas para ação da referência sem autorização explícita.
- Não derive tempo de palavra a partir da duração de uma frase. Sem alinhamento por palavra, use captions por frase.
- Não cubra rosto, livro ou texto de capa. Quebre em locuções naturais e limite o tamanho conforme preset.
- Confira acentos e grafia do glossário editorial em `src/features/captions/config/glossary.json`.
- Revise nomes de personagens citados com pesquisa na internet antes de fechar a transcrição e os sidecars. Priorize fontes oficiais da obra/editora, registre os links e a grafia confirmada nas notas/fontes do projeto e deixe nomes sem confirmação marcados para revisão. Ao padronizar a transcrição do próprio criador, use **Erick**; corrija “Eric” apenas quando a fala se refere a ele.
- SRT e VTT são exportações revisáveis; a versão embutida deve ser desativada se houver legendas externas para evitar duplicação.
- Para vídeos horizontais 16:9 destinados ao YouTube, preparar transcrição revisável e captions SRT/VTT externas para o painel Legendas do YouTube Studio. Não queimar essas captions no vídeo editado.
