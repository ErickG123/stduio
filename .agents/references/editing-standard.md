# Padrão de edição — vídeos longos e Shorts/Reels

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

## Shorts/Reels 9:16

- Formato de entrega 1080×1920. Preservar o assunto e a proporção; usar crop revisado e fundo desfocado/escuro quando isso mantiver capas e mãos visíveis.
- **Sem logo circular solta no topo durante a fala.** A marca pode integrar o bloco de assinatura do CTA. A regra da logo no alto à esquerda das thumbnails pertence às thumbnails, não ao corpo do vídeo vertical.
- **Título, legendas e CTA centralizados no eixo real do quadro.** Usar margens laterais simétricas, tomando a maior margem necessária às interfaces. Não alinhar ao centro de uma safe area assimétrica. Em 1080 px, a revisão atual reserva 150 px de cada lado.
- **Em derivados com área superior livre, manter um cabeçalho durante toda a fala:** nome completo da obra em até duas linhas, filete vermelho curto centralizado e tema do corte em tipografia menor. Branco pesado para a obra, tema em tom claro secundário, fade de 220 ms na entrada/saída. Na referência 1080×1920, nome em 50 px e tema em 40 px, centralizados acima da gravação. Abertura curta de 3–4 s continua como opção quando o enquadramento não reservar um cabeçalho; não deixar um bloco superior vazio por hábito.
- Preferir o nome completo da obra na identificação e nos títulos de publicação; não substituir pelo apelido “Yuri Verde” nesses campos. Manter a fala/caption fiel ao que foi dito e preservar nomes históricos de projetos quando necessário.
- Captions embutidas em blocos estáveis, brancas e pesadas, tarja preta translúcida com padding/cantos suaves, máximo de duas linhas e fade de 120 ms. Referência atual: 44 px em 1080×1920. Medir a largura com a fonte/peso realmente renderizados; contar caracteres sozinho não garante que a frase caiba.
- Posicionar captions abaixo da área principal quando houver espaço; não cobrir capas, mãos ou rosto. Quebrar locuções com sentido e preservar todos os termos da fala. Não inventar timestamps por palavra nem usar karaoke por padrão.
- **Não inserir uma capa ou outra arte só para preencher a saída do objeto.** O apoio precisa ter relação direta com a fala naquele momento, além de autorização. No corte sobre música, a capa variante do volume 1 foi rejeitada e removida; manter a gravação original, identificada pelo cabeçalho. Quando houver apoio pertinente, registrar motivo, asset e intervalo e usar proporção/entrada discreta. Não importar arte de outro projeto automaticamente.

## CTA e relação com o vídeo completo

- Reservar 3–4 s após a fala, sem nova locução quando não aprovada. Usar quadro final escurecido, marca integrada em uma linha com `@mangaatlas`, chamada principal, pergunta específica e ação curta para curtir/comentar/seguir.
- Agrupar os elementos em um bloco central com hierarquia clara. Logo pequena junto do identificador; chamada principal maior; pergunta e engajamento menores. Evitar logo enorme separada, filete isolado à esquerda e vários pedidos com o mesmo peso visual.
- Shorts anteriores à estreia anunciam **a data e o horário fornecidos/aprovados**. Não dizer que a review já está disponível. Exemplo de estrutura: “Review completa / [data] às [hora]”.
- Shorts posteriores usam chamada para assistir/continuar na review, após conferir sua publicação. O arquivo pode ser preparado antes; não afirmar que o vídeo já foi publicado ou relacionado no Studio.
- A chamada para o vídeo longo exige autorização; a URL/ID permanece ausente até ser informada e verificada. Não inventar links nem presumir que um link na descrição do Short substitua o recurso de vídeo relacionado.
- Uma campanha pode ter um teaser antes e dois cortes diferentes depois. Isso é uma opção editorial, não uma regra de alcance nem agenda automática. Definir temas/datas com o criador e registrar em `.agents/templates/release-plan.md`; manter horas desconhecidas em aberto.

## Áudio, entrega e identidade

- Medir fonte e render, conferir clipping, silêncio, inteligibilidade e sync; fazer escuta quando disponível. Melhorar volume sem comprimir excessivamente a voz. Denoise só quando necessário e após avaliação.
- Referência do master v3 aprovado: alvo de -18 LUFS e -1,5 dBTP; resultado -18,05 LUFS e -1,72 dBTP. São dados deste caso, não um filtro obrigatório para todas as gravações. Shorts extraídos de um master tratado preservam esse áudio e são medidos novamente; não normalizar duas vezes automaticamente. Em `shorts.json`, `audio.targetLufs` só age quando a diferença passa de 1 LU e usa ganho fixo, sem compressão.
- Thumbnails seguem a mesma família visual nos hauls e reviews: `.agents/references/youtube-thumbnails.md`.
- Registrar origem/licença dos assets, fontes factuais, manifesto, versões, justificativas e QA. Mídias pessoais ficam fora do Git; originais não são alterados. Remover derivados antigos apenas quando autorizado e com alvos exatos.
- Typecheck, testes aplicáveis, render reproduzível, decode/FFprobe, frames reais, texto e áudio fazem parte da entrega. Deixar limitações de escuta ou aprovação pendentes de forma explícita. Preparar arquivo/descrição/plano não equivale a publicar ou agendar.

## Consumo de memória

- A RAM do computador do criador é um limite rígido. Verificar memória disponível antes de render/análise pesada e monitorar durante a execução; limitar threads, sozinho, não garante consumo baixo.
- Não rodar tarefas de mídia em paralelo. Em composições complexas, renderizar segmentos curtos sequencialmente, com até 1 thread de filtro e 1 thread de codec por padrão. Fazer teste representativo na resolução final para medir RAM; baixa resolução serve apenas como prévia de layout. Uma normalização linear sem ramificações pode manter um encoder contínuo, monitorado, conforme o protocolo.
- Evitar grafos que decodificam a mesma fonte em várias ramificações simultâneas, buffers grandes e concatenação em memória. Usar intermediários em disco e limpar intermediários obsoletos após validação.
- Parar o processo se a memória disponível cair abaixo de 25% ou se o sistema começar a travar. Não repetir a mesma configuração; reduzir segmentos e decodificações simultâneas antes de retomar. Renders pesados precisam de acompanhamento contínuo.
