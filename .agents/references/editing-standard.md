# Padrão de edição — vídeos longos e Shorts

Consolidado com decisões de produção do criador. Usar como ponto de partida nos próximos projetos; conteúdo, datas, duração, assets e autorizações pertencem a cada briefing. Masters e revisões visuais que deram origem ao padrão ficam nos projetos locais do estúdio, junto com referências e mockups; esses materiais não fazem parte do repositório público. Novos renders continuam sujeitos à revisão do criador.

Para edição/revisão de longos, aplicar [edit-review-protocol.md](edit-review-protocol.md): timeline ativa, tentativa de fala que sai/continua, lista de inserções por ocorrência, câmera limpa, testes curtos antes do render longo e orçamento de RAM/disco. A exportação segue [media-export-validation.md](media-export-validation.md). Valores específicos de Yotsuba (por exemplo, duração de cards) não são defaults universais.

- **Ordem padrão de produção:** começar pelo vídeo completo horizontal 16:9. Fazer cortes, áudio, artes e captions/sidecars dessa edição e preparar o master para revisão. Só depois de o master horizontal ser aprovado, selecionar e produzir Shorts/Reels derivados dele. Não começar um projeto entregando apenas a versão vertical.

## Vídeos longos 16:9

- Preservar a gravação, a voz, as capas e os detalhes físicos. Fazer cortes limpos, com contexto, sem distorção ou mudança de proporção.
- Revisar pausas longas, correções e retomadas de fala na transcrição e na mídia. Remover a primeira tentativa quando a retomada correta estiver identificada. Não cortar informação útil só porque um trecho contém palavras parecidas com outro.
- Marcar se cada tempo informado pelo criador pertence ao original ou ao master editado. Depois dos cortes, recalcular todos os overlays e sidecars pela mesma timeline. Respeitar atraso inicial de streams; não zerar só o áudio ou só o vídeo.
- Preservar a palavra final e um respiro curto. Remover a cauda silenciosa desnecessária depois da despedida, conferindo o limite real da fala.
- Entregar vídeo sem captions queimadas e transcrição `.md` + `.srt`/`.vtt` externos sincronizados para o YouTube Studio. Uma correção editorial pontual solicitada pelo criador pode aparecer em tela com a redação exata; isso não transforma o master em vídeo legendado.

## Artes, capas e logos nos longos

- **A faixa lateral aparece somente durante inserções de imagens de apoio.** Enquanto uma arte lateral estiver visível, reduzir proporcionalmente a gravação para a área restante e preservar o quadro inteiro; adaptar a largura da faixa ao material. Fora desses intervalos, a gravação deve voltar a preencher o quadro horizontal 16:9 inteiro (1920×1080), sem faixa vazia, margem ou moldura reservada. Não deixar a imagem principal permanentemente reduzida.
- Centralizar a arte dentro da área reservada. Usar `contain`, respiro uniforme e a capa inteira; não cortar bordas, número do volume, título ou logo para caber em um card.
- Manter tratamento discreto em preto/carvão, branco e acento vermelho. Evitar molduras grossas, combinação de bordas vermelha/amarela e caixas apertadas que pareçam conter uma imagem vazando.
- Logos oficiais completos, com símbolo e nome quando fizerem parte do arquivo original. Não substituir a logo do Radiohead só pelo nome. Preservar alpha e proporções; comparar tamanho visual, alinhamento e respiro entre logos, não apenas dimensões dos arquivos.
- Sincronizar a inserção com a menção real e o tempo de leitura. Usar entradas/saídas suaves; referência atual de 300 ms, ajustável ao trecho. Não deixar artes permanentemente no centro da gravação.
- Para artes centrais, manter a filmagem em movimento e em tela cheia por trás da imagem durante toda a entrada, permanência e saída. Nunca usar o enquadramento lateral como etapa intermediária do fade: isso causa um flick da barra e uma mudança de escala. Reconstruir a partir da filmagem limpa quando a base já tiver a lateral embutida. Evitar repetir a mesma colagem/capa em menções consecutivas quando a primeira inserção já cumpriu o papel informativo.
- Mostrar prévias de enquadramentos novos antes de um render longo. Conferir início, meio, fim e entrada/saída de cada inserção no MP4 renderizado.
- Prints de playlists podem acompanhar a fala correspondente. Links entram na descrição apenas depois de verificação; não extrair ou tocar músicas de streaming sem licença/autorização.

### Medidas e tempos publicados

Medidos nos vídeos entregues (Hirayasumi v9, Yotsuba v10, Romance em Home Office). O fluxo atual foi comparado quadro a quadro com eles e repete o desenho. Tudo em 1920x1080.

| Peça | Para que serve | Desenho | Tempo na tela |
|---|---|---|---|
| Barra lateral (`rail`) | capa de volume que Erick não tem, outra obra citada, anime ou live-action citado, cenário real | faixa de 392 px à esquerda, fundo (15,16,18), linhas vermelhas (202,0,36) em cima e embaixo, título curto em maiúsculas; câmera inteira em 1504x846; uma ou duas capas | 3,6 a 15,3 s |
| Card central (`center`) | colagem de volumes, página de pré-venda, algo que precisa ser lido | arte de até 980x980, ou 1540x900 se for larga, cantos de 24 px e sombra; câmera inteira em movimento atrás | 6 a 13 s |
| Correção de fala (`notes`) | palavra, nome ou ano dito errado | texto branco de 54 px, caixa preta translúcida, centro inferior; só o termo certo com asterisco, como `2025*` ou `leitor*` | 1,2 a 1,5 s para uma palavra; 3 a 5 s para nome ou frase |
| Ficha do mangá (`info`) | preço, editora, lançamento, volumes | card no canto inferior esquerdo, variante para a barra lateral e vertical para Shorts | 6 a 8 s |

- Capa de volume que Erick não tem recebe título que identifique o volume, como `VOLUMES 10 + 11`, para não parecer parte da coleção.
- Correção não abre barra lateral nem reduz a câmera. Pode aparecer sobre uma barra que já esteja na tela. A redação é a aprovada por Erick e entra no instante da palavra errada.
- Os tempos são referência: a fala e a leitura decidem.

### Dados do mangá na tela

- Todo valor precisa de `source` (página consultada) e `checkedAt` (data). O comando recusa a ficha sem isso. O que não for confirmado fica fora, sem estimativa.
- Use o **preço de capa** da edição brasileira, nunca promoção de loja. Se ele variar por volume, diga qual: `R$ 46,90 (vol. 10)`. O card escreve o mês da consulta ao lado do rótulo.
- Preço consultado há mais de 45 dias gera um aviso. Confira de novo no dia do render.
- Valor que Erick pagou só entra se for dito ou informado por ele, com rótulo próprio, como `Paguei`.
- Uma ficha por obra, de 3 a 6 dados. Se o livro estiver sendo mostrado de perto, use a variante da barra lateral, que não cobre a capa.

## Shorts 9:16

Por enquanto os Shorts são feitos só para o YouTube (decisão de Erick, 26/12/2026).

### Layout aprovado (degradê, dezembro de 2026)

Erick recusou o vídeo em faixa no meio com card sobre o livro, achou estranho o espaço da primeira versão da opção A e escolheu o degradê. Medidas em 1080x1920:

| Área | Posição | Conteúdo |
|---|---|---|
| Vídeo | y 0 a 1300 | recorte da câmera que segue o livro |
| Degradê | y 1110 a 1300 | do vídeo até o fundo (15,16,18); só fica opaco onde o vídeo acaba |
| Legenda | centro em y 1306 | 58 px, até duas linhas, sem tarja, com sombra suave |
| Painel | x 170 a 910, y 1398 a 1640 | capa ou número à esquerda; obra, traço vermelho e tema, ficha ou card |
| Reservado | abaixo de y 1640 e à direita de x 910 | botões, nome do canal e título no YouTube |

- **Enquadramento:** rostos, balões e título da capa acima de y 1110.
- **Limite de baixo:** medido no YouTube em celular (dezembro de 2026), o nome do canal começa em y 1700 com título de uma linha. Erick pediu os textos o mais baixo possível; não descer além de y 1640.
- **O painel não fica o vídeo todo.** Erick pediu que ele apareça conforme o tipo e o assunto do Short (26/12/2026):
  - Título: só nos primeiros segundos, cerca de 4 s.
  - Ficha ou ranking: só enquanto Erick fala daquilo, de 4 a 6 s.
  - Conversa, cena ou opinião: só a abertura; no resto, a legenda e a imagem.
  - Ranking na abertura já traz o nome da obra e dispensa o título.
  - Os momentos são propostos junto com os cortes, e Erick aprova os dois de uma vez.
- **Sem o painel,** o vídeo cresce até y 1560, o degradê vai de y 1370 a 1560 e a legenda desce para y 1566, em 0,4 s e sem pulo. A imagem perde cerca de 8% de cada lado: conferir balões e títulos perto das bordas. Em `"crop": "wide"` nada muda de lugar.
- Com o painel aberto, só o conteúdo troca: o texto antigo sai antes de o novo entrar, e a capa igual fica parada. `cover` em `shorts.json` é a capa do estado normal.
- **Ficha:** mesma família da horizontal, que Erick aprovou como padrão dos longos: capa, obra, autor (`detail`), traço vermelho, preço em destaque e até 2 outros dados. O volume do preço vai no rótulo (`Vol. 10`).
- **Ranking:** número branco em quadro vermelho, no lugar da capa. O amarelo não é usado em vertical.
- A legenda quebra por frase: depois de vírgula, ponto ou pausa, e nunca em palavra que pede a seguinte ("que", "não", "de").
- Só `center` (capa que Erick não tem) e `notes` (correção curta) ficam sobre a câmera.
- Coleção aberta, página dupla ou trecho do master com barra lateral usam `"crop": "wide"`, que mostra o quadro 16:9 inteiro.
- **Volume:** o padrão de áudio abaixo.

- Formato de entrega 1080×1920. Preservar o assunto e a proporção; o recorte é revisado para manter capas e mãos visíveis.
- **Sem logo circular solta no topo durante a fala.** A marca pode integrar o bloco de assinatura do CTA. A regra da logo no alto à esquerda das thumbnails pertence às thumbnails, não ao corpo do vídeo vertical.
- **Legendas, painel e CTA centralizados no eixo real do quadro.** Dentro do painel, o texto é alinhado à esquerda, ao lado da capa.
- **Título no painel:** nome completo da obra e, embaixo, o tema menor, na abertura ou nos momentos de `panel`.
- Preferir o nome completo da obra na identificação e nos títulos de publicação; não substituir pelo apelido “Yuri Verde” nesses campos. Manter a fala/caption fiel ao que foi dito e preservar nomes históricos de projetos quando necessário.
- Captions embutidas em blocos estáveis, brancas e pesadas, máximo de duas linhas e fade de 120 ms. Nos Shorts, sem tarja: uma sombra suave garante a leitura sobre o degradê. Medir a largura com a fonte/peso realmente renderizados; contar caracteres sozinho não garante que a frase caiba.
- Posicionar captions abaixo da área principal quando houver espaço; não cobrir capas, mãos ou rosto. Quebrar locuções com sentido e preservar todos os termos da fala. Não inventar timestamps por palavra nem usar karaoke por padrão.
- **Não inserir uma capa ou outra arte só para preencher a saída do objeto.** O apoio precisa ter relação direta com a fala naquele momento, além de autorização. No corte sobre música, a capa variante do volume 1 foi rejeitada e removida; manter a gravação original, identificada pelo painel. Quando houver apoio pertinente, registrar motivo, asset e intervalo e usar proporção/entrada discreta. Não importar arte de outro projeto automaticamente.

## CTA e relação com o vídeo completo

- Shorts terminam na peça animada de 4,5 s, no estilo da intro (`src/compositions/ShortClosing.tsx`), com um trecho da música da intro abaixo da voz (-24 LUFS, entrada e saída suaves) e sem nova locução: a estante se enche e escurece, a logo entra com 480 px, depois `@mangaatlas`, a pergunta (até 80 px, linha a linha, cerca de 3 s na tela) e os ícones CURTA, COMENTE e INSCREVA-SE em sequência. Texto branco e vermelho, nunca amarelo. Tudo entre y 230 e 1470 e entre x 150 e 930.
- A pergunta tem até três linhas curtas. Com `phase`, uma linha vermelha acima dela anuncia a review completa.
- Logo, pergunta e ações grandes, em um bloco central. Erick recusou o encerramento parado, com logo e textos miúdos.
- Shorts anteriores à estreia anunciam **a data e o horário fornecidos/aprovados**. Não dizer que a review já está disponível. Exemplo de estrutura: “Review completa / [data] às [hora]”.
- Shorts posteriores usam chamada para assistir/continuar na review, após conferir sua publicação. O arquivo pode ser preparado antes; não afirmar que o vídeo já foi publicado ou relacionado no Studio.
- A chamada para o vídeo longo exige autorização; a URL/ID permanece ausente até ser informada e verificada. Não inventar links nem presumir que um link na descrição do Short substitua o recurso de vídeo relacionado.
- Uma campanha pode ter um teaser antes e dois cortes diferentes depois. Isso é uma opção editorial, não uma regra de alcance nem agenda automática. Definir temas/datas com o criador e registrar em `.agents/templates/release-plan.md`; manter horas desconhecidas em aberto.

## Áudio, entrega e identidade

- Medir fonte e render, conferir clipping, silêncio, inteligibilidade e sync; fazer escuta quando disponível. 
- **Volume padrão, em longos e Shorts: -16 LUFS, pico até -1,5 dBTP** (Erick escolheu de ouvido em 27/12/2026, entre três amostras; a -14 LUFS a voz soou estourada e igual demais). Todo vídeo passa pela análise de voz e tem um relatório, `voz.md`.
- **Voz nivelada por trecho.** Erick grava com o microfone do celular, perto, e às vezes baixa o tom no meio da fala. Só esses trechos sobem, até 7 dB, com rampas suaves; as pausas descem 3 dB. Depois vêm uma compressão leve e um limitador. Isso substitui a regra antiga de nunca comprimir a voz. Variações de até 2,5 dB não são tocadas, para manter a entonação.
- **Medido em três gravações reais:** de -25 a -28 LUFS, com 19 a 60 trechos baixos cada. O som da sala fica perto de -70 dB e continua baixo no volume final, sem precisar de redução de ruído nem de correção de timbre. As duas entram sozinhas, e leves, quando a análise mostrar que faltam.
- **Música sempre abaixo da voz:** intro 2 LU, tela final 5 LU, encerramento do Short 6 LU. O ganho é calculado no render.
- Vários clipes: a fala é igualada na junção, com um ganho por clipe.
- Referência do master v3 aprovado: alvo de -18 LUFS e -1,5 dBTP; resultado -18,05 LUFS e -1,72 dBTP. São dados deste caso, não um filtro obrigatório para todas as gravações. Shorts extraídos de um master tratado preservam esse áudio e são medidos novamente; não normalizar duas vezes automaticamente. O padrão atual, abaixo, substitui esse alvo.
- Thumbnails seguem a mesma família visual nos hauls e reviews: `.agents/references/youtube-thumbnails.md`.
- Registrar origem/licença dos assets, fontes factuais, manifesto, versões, justificativas e QA. Mídias pessoais ficam fora do Git; originais não são alterados. Remover derivados antigos apenas quando autorizado e com alvos exatos.
- Typecheck, testes aplicáveis, render reproduzível, decode/FFprobe, frames reais, texto e áudio fazem parte da entrega. Deixar limitações de escuta ou aprovação pendentes de forma explícita. Preparar arquivo/descrição/plano não equivale a publicar ou agendar.

## Consumo de memória

- A RAM do computador do criador é um limite rígido. Verificar memória disponível antes de render/análise pesada e monitorar durante a execução; limitar threads, sozinho, não garante consumo baixo.
- Não rodar tarefas de mídia em paralelo. Em composições complexas, renderizar segmentos curtos sequencialmente, com até 1 thread de filtro e 1 thread de codec por padrão. Fazer teste representativo na resolução final para medir RAM; baixa resolução serve apenas como prévia de layout. Uma normalização linear sem ramificações pode manter um encoder contínuo, monitorado, conforme o protocolo.
- Evitar grafos que decodificam a mesma fonte em várias ramificações simultâneas, buffers grandes e concatenação em memória. Usar intermediários em disco e limpar intermediários obsoletos após validação.
- Parar o processo se a memória disponível cair abaixo de 25% ou se o sistema começar a travar. Não repetir a mesma configuração; reduzir segmentos e decodificações simultâneas antes de retomar. Renders pesados precisam de acompanhamento contínuo.
