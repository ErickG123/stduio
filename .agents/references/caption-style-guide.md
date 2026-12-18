# Guia de captions

- Branco, sans-serif pesada e legível, borda/sombra escura, no máximo duas linhas por bloco.
- Vermelho destaca palavras selecionadas; amarelo é ênfase rara e editorial.
- Collection/Unboxing e long form usam bloco estável e discreto. Shorts/News podem usar grupo de palavras sincronizadas quando houver timestamps por palavra confiáveis.
- **Padrão Mangá Atlas para Reels/Shorts de haul e coleção:** texto branco em sans-serif pesada, sobre tarja preta translúcida com respiro; usar cantos suaves quando o renderizador permitir. Manter frases naturais em até duas linhas. Aplicar fade curto de 120 ms na entrada e saída, sem animação palavra a palavra por padrão. Ajustar posição à safe area e ao conteúdo físico em quadro.
- Quando o criador fornecer um título, usar uma abertura breve com texto branco em negrito e filete vertical vermelho, sombra/contraste discreto e fade de cerca de 220 ms. Manter o título por aproximadamente 3–4 s numa área superior segura, sem cobrir capa, lombada ou mãos.
- **Padrão de encerramento Reels/Shorts:** reservar um pós-roll de 3–4 s depois da despedida para um CTA de engajamento — seguir `@mangaatlas`, curtir e comentar com uma pergunta ligada ao conteúdo. Usar quadro final ou card escurecido, texto branco em negrito, filete vermelho e fade curto; deixar o áudio em silêncio durante o card quando não houver locução aprovada.
- O CTA de engajamento orienta interação com o perfil e a publicação. Link ou chamada para um vídeo longo relacionado continua dependendo de aprovação explícita.
- Proponha uma pergunta de comentário específica ao conteúdo e deixe a redação do CTA visível para revisão editorial antes da publicação.
- Referências visuais aprovadas orientam apenas tratamento visual. Não importar falas, nomes, imagens, músicas, identificadores ou chamadas para ação da referência sem autorização explícita.
- Não derive tempo de palavra a partir da duração de uma frase. Sem alinhamento por palavra, use captions por frase.
- Não cubra rosto, livro ou texto de capa. Quebre em locuções naturais e limite o tamanho conforme preset.
- Confira acentos e grafia do glossário editorial em `src/features/captions/config/glossary.json`.
- SRT e VTT são exportações revisáveis; a versão embutida deve ser desativada se houver legendas externas para evitar duplicação.
- Para vídeos horizontais 16:9 destinados ao YouTube, preparar transcrição revisável e captions SRT/VTT externas para o painel Legendas do YouTube Studio. Não queimar essas captions no vídeo editado.
