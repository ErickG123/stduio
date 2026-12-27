# Padrão de thumbnails — Mangá Atlas

Padrão definido a partir da thumbnail aprovada de **Yuri Verde — Review + Curiosidades** e confirmado pela thumbnail de **O Melhor Engenheiro do Mundo** enviada pelo criador. Aplicar às thumbnails horizontais do canal, incluindo hauls, reviews e curiosidades. A referência visual enviada pelo criador tem prioridade sobre versões geradas que desviem da composição.

## Estrutura visual

- Formato 16:9, exportação de produção 1280×720 em JPG e PNG. Preservar um master e os insumos.
- Foto real do vídeo em destaque à direita; usar o primeiro frame quando ele mostrar bem as obras. Preservar capas, personagens, números, lombadas, editoras e proporções.
- Fundo preto/carvão com área escura livre à esquerda para a tipografia. Ajustes leves de exposição e contraste são permitidos; evitar redesenhar a arte dos livros.
- Logo **circular original** no alto à esquerda, sem quadro quadrado. Aplicar o arquivo `public/brand/manga-atlas-logo-circular.png` como asset, sem pedir que a IA recrie a marca.
- Título principal em caixa alta, com sans-serif pesada e condensada. Usar o título completo aprovado pelo criador; não omitir palavras para encurtar sem autorização. Se necessário, quebrar em três linhas e reduzir o corpo mantendo leitura em miniatura. Primeira linha branca; linhas seguintes amarelas.
- Filete vermelho curto abaixo do título; texto secundário branco em uma ou duas linhas.
- Pequenos acentos diagonais vermelhos nos cantos esquerdos, sem acumular molduras ou efeitos.
- Livros e tipografia devem ter contraste e leitura em uma prévia de cerca de 320×180.

## Hierarquia e limites

Referência em 1280×720:

- Montagem padrão: `npm run thumbnail -- <projeto>`, a partir de `.agents/templates/thumbnail.example.json`. O comando reproduz exatamente as thumbnails aprovadas de Yotsuba&! e Hirayasumi; as medidas abaixo são as dele e valem para as próximas.
- Logo: x=29, y=15, tamanho 150×150. Acentos vermelhos nos cantos: (0,0)–(85,0)–(0,148) e (0,588)–(0,719)–(84,719).
- Painel `#030405` sólido até x=400, com degradê até x=460. Fonte Impact.
- Título de duas linhas: branco em y=205 (até 80 px) e amarelo em y=291 (até 88 px). De três linhas: y=200, 266 e 342. Filete vermelho de (29,408) a (386,420).
- Secundário branco em y=450 (50 px) e y=501 (49 px). Rodapé amarelo opcional, como EDIÇÃO JAPONESA, em y=587 (43 px).
- Texto a partir de x=29, até 357 px de largura. Ajustar o tamanho para caber, preservando a família visual e evitando sobrepor a obra principal.
- Medir os glifos completos, incluindo pontuação como `&!`, contra a área preta sólida real, mantendo pelo menos 12 px de respiro antes do degradê/fotografia. A largura nominal do bloco não autoriza o texto a invadir o degradê. Reduzir o corpo quando necessário; conferir também a prévia 320×180.
- Filete e texto secundário seguem o fim do bloco de título, que pode ocupar duas ou três linhas; manter respiro. Não transformar o subtítulo em uma tarja amarela com letras vermelhas.
- Foto ocupa a área restante, com a obra principal reconhecível. Pode adaptar o enquadramento ao número de livros sem trocar a hierarquia visual.
- Não trocar o enquadramento, redesenhar a logo, alterar a arte das capas ou gerar novamente elementos fiéis quando a composição de referência já estiver disponível. Para correções textuais, preservar o restante da arte e recompor apenas o bloco tipográfico.

## Variante para Top 5 (estilo aceito por Erick em 26/12/2026)

- `"style": "ranking"`: duas linhas de título muito maiores (150 e 104 px) e secundário de 62 px, porque a foto divide a atenção entre várias capas. Logo, paleta, fonte e filete são os mesmos.
- `"hidden"`: os 4 cantos do livro do primeiro lugar, em 1280x720. O comando cobre o livro com uma silhueta escura, contorno vermelho e "#1". Na gravação, deixar esse livro na frente dos outros.
- O canto inferior direito fica livre: o YouTube mostra ali a duração do vídeo.

## Textos por conteúdo

| Conteúdo | Primeira linha | Segunda linha | Secundário |
|---|---|---|---|
| Review e curiosidades do Yuri Verde | YURI | VERDE | REVIEW + / CURIOSIDADES |
| Haul de novembro e dezembro | MANGÁ | HAUL | NOV + DEZ |
| Top 5 do ano, com `"style": "ranking"` | TOP 5 | DE 2026 | MINHAS / COMPRAS |
| O Melhor Engenheiro do Mundo — Review + Curiosidades | O MELHOR / ENGENHEIRO / DO MUNDO | — | REVIEW + / CURIOSIDADES / VOLUME 1 |

Variar o assunto e os livros; manter logo, paleta, tipografia, hierarquia e tratamento de fundo. Não usar uma direção visual diferente para cada vídeo. Não adicionar notas, opiniões, chamadas, rostos ou acontecimentos não fornecidos pelo criador.

## Referências e execução

- Dados genéricos de composição, margens e recursos: [production-reference-data.json](production-reference-data.json). São coordenadas de referência para adaptar ao título real; o JSON não altera os tokens executáveis automaticamente.
- Fotos de estilo em `.agents/references/assets/` e projetos de produção são referências locais, fora do Git público. Não presumir que existam num clone novo; os dados genéricos e este guia registram a composição reutilizável.

- Este guia e o comando `npm run thumbnail` são a referência do padrão. As imagens de Yuri Verde, Bocchi, Mangá Haul e O Melhor Engenheiro do Mundo foram removidas do estúdio após a publicação, com autorização de Erick; as versões finais estão no canal.
- Brief reutilizável: `.agents/templates/youtube-thumbnail-brief.md`.
- Não confiar em texto criado por image_gen para o título final. Montar o texto de forma determinística e conferir cada palavra e acento visualmente. Em image_gen, fornecer a foto real como conteúdo e a thumbnail aprovada como referência **somente de estilo**. Não importar capas, títulos ou informações da referência para outro vídeo.
- Preferir composição com a foto e a logo originais; quando houver geração, conferir e recompor os assets que precisem permanecer fiéis. Guardar prompt, modo da ferramenta, fontes, versões e QA no projeto.
- Salvar a imagem final no projeto e na pasta de entrega. Preservar a versão anterior e preparar a substituta localmente; não afirmar que a thumbnail foi trocada no YouTube sem executar essa ação autorizada.
