# Movimento em vídeo: planejar e revisar

Use em intro, tela final, cards e qualquer animação nova. Para o movimento dentro de um vídeo longo, `editing-standard.md` continua valendo. A skill `motion-design` (`.claude/skills/motion-design/`) explica curvas e coreografia; em caso de diferença, vale este guia.

## Padrão do canal

- Referência aprovada: a intro da estante (`src/compositions/ChannelIntro.tsx`). Movimento contínuo, um só deslocamento de câmera, sem tremor e sem corte seco.
- Chegada desacelera, saída acelera, câmera suaviza nas duas pontas. Sem quique, elástico ou giro.
- Fade de artes e cards: 300 ms. Legendas de Shorts: 120 ms. Cabeçalho de Shorts: 220 ms.
- Um elemento principal por vez. Em sequência, cada item começa poucos quadros depois do anterior.
- Texto fica parado enquanto precisa ser lido, por pelo menos 1 s mais 0,3 s por palavra.
- Card sobre a gravação entra só com opacidade: a câmera já traz o movimento. Isso vale sobre a regra da skill que evita animar só a opacidade.

## Antes de animar: ficha do plano

| Campo | Pergunta |
|---|---|
| Função | O que a pessoa precisa entender ou sentir aqui? |
| Entrada, permanência, saída | Em que quadros cada uma começa? |
| Foco | Para onde o olho vai primeiro? |
| Ligação | O que continua visível da cena anterior? |
| Som | Qual batida ou palavra marca o momento? |
| Material | Qual é a origem e a licença de cada imagem e som? |

## Revisão

Olhe uma folha de quadros a cada 0,5 s, quadros seguidos dos movimentos mais rápidos e imagens em tamanho real dos textos. Quem revisa não deve ser quem animou: peça a outra sessão ou agente. Dê nota de 1 a 10 e liste até cinco correções por impacto, com tempo, problema visível e ajuste.

1. A ideia é clara e aparece no primeiro segundo.
2. O movimento não tem salto, parada brusca, tremor nem trecho morto sem querer.
3. O texto cabe, tem contraste e dá tempo de ler.
4. Capas e logo estão inteiras, nítidas e sem distorção.
5. A imagem acompanha o som e não há corte no áudio.
6. O quadro final funciona sozinho.

## Sinais de cara de slide ou de modelo pronto

- Texto pequeno solto nos cantos, contador do tipo “01 / 05” e barra de progresso sem função.
- Linha pequena em maiúsculas espaçadas em cima de todo título.
- Dados de produção na tela, como FPS, versão ou código de tempo.
- Título à esquerda com imagem à direita repetido em todas as cenas.
- Título digitado letra por letra sem motivo.

O número grande dos cards de ranking e as informações pedidas por Erick não entram nessa lista.

## Trechos lentos do vídeo longo

`npm run analyze` lista trechos de 20 s ou mais com a imagem quase parada. Não é defeito por si só: se a fala prende, deixe. Se a fala cita uma capa, um personagem ou uma comparação, avalie nesta ordem: detalhe da própria gravação, capa lateral, card. Uma imagem basta; não preencha por preencher.

Ideias adaptadas, sem copiar código: [mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) (MIT), [cinetic](https://github.com/Leonxlnx/cinetic) (MIT), [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) e [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) (Apache-2.0).
