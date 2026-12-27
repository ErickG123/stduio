# Protocolo de edição e revisão de longos

Aplicar em edições horizontais e revisões de masters. Consolidado após os problemas observados em Yotsuba; exemplos, durações e decisões daquele vídeo não são regras editoriais universais. A referência visual continua em [editing-standard.md](editing-standard.md).

## Antes de editar

1. Identificar a versão efetivamente revisada pelo criador. Registrar arquivo, duração, FPS e se os tempos são da fonte ou desse master. Manter uma única timeline ativa no manifesto, com mapa fonte → saída em segundos e quadros.
2. Verificar que a fonte e os assets existem e são legíveis. Importar a filmagem por cópia para armazenamento local estável, fora do Git. Não depender apenas do arquivo em Downloads. Preservar original, último master aprovado, câmera limpa e manifesto até concluir a revisão; limpar derivados somente com autorização e alvos conferidos.
3. Ler as correções já aprovadas. Alterar somente os eventos/trechos solicitados. Uma correção posterior pode substituir uma decisão anterior; registrar isso sem reaplicar instruções obsoletas.
4. Conferir RAM disponível e espaço em disco. Somar saída, intermediários simultaneamente necessários, cópia de montagem/faststart e margem operacional; não iniciar se não couber. Nunca apagar originais ou o último master aprovado para abrir espaço.

## Cortes de fala: confirmar a tentativa que deve sair

- Inspecionar uma janela curta com contexto antes e depois do erro. Registrar o texto que permanece antes do corte, a tentativa removida e o começo correto após o corte. Para retomadas, ouvir as duas tentativas quando houver escuta disponível.
- ASR longo pode juntar duas tentativas e omitir justamente a repetição. Quando o relato do criador divergir da transcrição, retranscrever só a janela, com palavras/timestamps quando disponíveis; cruzar com a mídia, o silêncio e a forma de onda. Não insistir no ASR antigo como fonte de verdade.
- Não cortar uma frase completa apenas porque o intervalo aproximado a atravessa. Preservar introduções como “eu quero fazer uma pergunta para vocês” e retirar somente a primeira tentativa repetida quando isso for solicitado.
- Colocar limites entre palavras, com respiro natural e fade curto onde resolva clique. Não aplicar uma duração fixa de crossfade ou subtrair quadros em todos os joins automaticamente. Qualquer sobreposição que encurte a timeline deve entrar no mesmo mapa usado pelo vídeo e pelas legendas.
- Renderizar e conferir a emenda curta antes de remontar o master. Checar o texto reconhecido antes/depois; uma ocorrência no ASR não substitui a escuta. Se não puder ouvir, registrar essa limitação e a evidência usada; não declarar áudio “100% revisado”.
- Preservar a palavra final inteira e o respiro após “Falou”. Não remover uma cauda de duração fixa sem conferir o fim real da voz.

## Eventos de imagem e enquadramento

- Para cada inserção ativa, manter ID de ocorrência, asset, motivo/menção, entrada/saída na timeline atual, layout (`central`, `lateral` ou `somente legenda`) e fades. Diferenciar ID de ocorrência de ID do arquivo: a mesma imagem pode ter duas menções legítimas.
- **Central:** câmera limpa, em movimento e em tela cheia durante toda a entrada/permanência/saída. Apenas o card muda de opacidade. Não interpolar, redimensionar ou revelar por um quadro um layout lateral embutido no fundo. Não usar preto opaco, frame congelado ou imagem duplicada como base.
- **Lateral:** faixa e redução proporcional da câmera existem somente enquanto a arte lateral aparece. Central e lateral são mutuamente exclusivos nesse instante. Retornar ao quadro completo ao terminar. Uma sequência central → lateral começa a lateral depois de a central sair.
- **Somente legenda:** não ativar faixa lateral nem reduzir a câmera. Manter o estilo e posição da correção aprovada. Se uma lateral já estiver na tela por outro motivo, ela continua. Medidas e tempos em [editing-standard.md](editing-standard.md).
- Colagens de muitos volumes e capturas com texto precisam de tamanho legível; preferir o centro quando a lateral as torna pequenas. Capas completas, sem esticar, números/obi/lombadas preservados e cantos suaves quando aplicáveis.
- Começar com fades de aproximadamente 300 ms quando forem adequados, conferindo o vídeo real. Não reiniciar o fade num limite interno de segmento. Cards consecutivos não podem introduzir um frame preto, uma barra ou zoom intermediário.
- Duração segue a menção e o tempo de leitura. Pré-venda/assinatura não ficam por toda a explicação só porque o assunto continua. Encurtar a permanência do card sem cortar a fala.
- Remover uma repetição somente na ocorrência indicada. Não remover todas as utilizações de um asset nem impor “uma única aparição” por padrão. Manter uma lista atual das inserções; conferir o que restou depois de retirar um evento. Os 8 s/6 s de pré-venda/assinatura de Yotsuba são decisões desse projeto.

## Render com consumo controlado

- Um trabalho pesado por vez; por padrão, um thread de filtro e um de codec. Threads limitadas não bastam: medir o pico real e monitorar a memória durante cada processo e durante processamento em bibliotecas dentro de Python/Node.
- Testar primeiro uma janela representativa no tamanho final, incluindo o filtro/transição mais pesado. A prévia de baixa resolução serve ao layout, mas não estima o pico de RAM do render final.
- Definir orçamento de processo no plano; neste workspace, começar de forma conservadora com até 1 GiB por processo. Parar se o orçamento for excedido, a RAM livre cair abaixo de 25% ou o computador ficar lento. Não repetir a mesma configuração após falha.
- Usar segmentos curtos sequenciais para composições complexas e intermediários em disco. Evitar splits de toda a filmagem, cadeias de trims/concat/crossfade que retêm frames futuros e decodificações simultâneas da mesma fonte.
- Uma normalização linear de codec pode usar um decoder/encoder contínuo, sem ramificações, com memória monitorada e limitada. Isso mantém um único conjunto de parâmetros sem o grafo pesado de edição; não é uma autorização para render paralelo.
- Em ajuste localizado, testar o patch e os limites de junção. Copiar o restante por stream copy somente com keyframes, timestamps e SPS/PPS compatíveis. Se forem incompatíveis, normalizar antes de juntar; não publicar um MP4 misturado.
- Não empilhar um script completo por versão nem reencodar todo o vídeo para cada troca de card. Preferir configuração ativa + compositor reutilizável, câmera limpa e patches rastreáveis. Revalidar a entrega final; reutilizar evidências anteriores somente para conteúdo que realmente permaneceu idêntico.

## Conferência antes do master longo

1. Conferir a emenda falada e o texto mantido.
2. Renderizar amostras reais que atravessem entrada, permanência e saída de cada tipo de card alterado. Quando o defeito for do compositor comum, revisar todas as ocorrências afetadas, não apenas o primeiro exemplo relatado.
3. Inspecionar ao menos os quadros imediatamente antes da entrada, durante o fade, no meio, durante a saída e depois. Nas emendas de layouts, conferir também os quadros contíguos e o movimento da janela curta; um único frame estável não detecta flick.
4. Medir memória/disco e validar os parâmetros do patch. Só então remontar o master.
5. Na entrega, executar [media-export-validation.md](media-export-validation.md), atualizar a lista de eventos e os sidecars, e registrar evidências e limitações no relatório. Typecheck ou decode FFmpeg isolados não provam qualidade editorial ou compatibilidade no player do usuário.

## Texto, legendas e thumbnail

- Recalcular SRT/VTT e transcrição a partir da timeline final, preservando espaços, acentos e todas as falas mantidas. Palavras ASR com duração zero não devem desaparecer do texto: integrá-las à frase e sinalizar a incerteza de timing. Ordem/duração válidas não provam que a legenda está completa ou correta.
- Manter as regras de grafia oficial de nomes e **Erick** nas skills de transcrição/captions. Horizontal continua com SRT externo; não queimar legendas por acidente durante uma revisão visual.
- Em thumbnail do padrão aprovado, partir do frame/foto real e da logo original. Não redesenhar a capa para corrigir texto. Medir os glifos completos, inclusive `&!`, dentro do preto sólido com respiro; conferir a miniatura 320×180. Em correção pontual, verificar que o resto da arte permaneceu igual.
- Metadados seguem o assunto real, o título completo e o quadro escolhido pelo criador. Não transportar datas de estreia de Shorts para a descrição do longo, nem inventar preço/URL ou disponibilidade atual.
