# Qual modelo usar em cada etapa

Objetivo: gastar menos sem perder qualidade. Sonnet executa; Opus planeja e resolve o que é difícil.

| Etapa | Modelo | Como |
|---|---|---|
| Receber gravação, transcrever e propor pausas | Sonnet | agente `transcricao-e-qa` |
| Planejar a estrutura de um vídeo novo | Opus | modo de planejamento ou agente `direcao-editorial` |
| Preencher `edit.json` a partir do plano | Sonnet | sessão normal |
| Cards, thumbnail e legendas | Sonnet | sessão normal, com as skills do projeto |
| Shorts, títulos e descrições | Sonnet | agente `shorts-e-publicacao` |
| Render e validação | nenhum durante o render; Sonnet lê o resultado | comandos `npm run` |
| Ajuste simples pedido na revisão | Sonnet | sessão normal |
| Erro que o Sonnet não resolveu em duas tentativas | Opus | modo de planejamento ou agente `direcao-editorial` |
| Skill nova ou mudança na estrutura do estúdio | Opus | modo de planejamento |

## Como está configurado

- `.claude/settings.json` usa `opusplan`: Opus no modo de planejamento e Sonnet na execução. Vale para sessões novas nesta pasta.
- Um modelo escolhido na sessão com `/model` tem prioridade sobre esse arquivo. Confira o modelo mostrado ao abrir a sessão no aplicativo.
- Os agentes em `.claude/agents/` têm modelo fixo. Para chamar um deles: “use o agente transcricao-e-qa no projeto MA-ID”.
- O Codex não lê esses arquivos. Ele segue `AGENTS.md`, as skills e os mesmos comandos.

## Hábitos que economizam

- Use `/clear` ao trocar de vídeo. As decisões ficam em `edit.json`, `shorts.json` e no plano de revisão.
- Prefira os comandos do projeto a pedir um script novo.
- Peça todas as correções de uma revisão em uma mensagem, com os tempos.
- Use agente para tarefa de saída longa, como transcrição e validação. Para uma pergunta ou edição pequena, a sessão normal gasta menos, porque cada agente começa lendo o contexto do zero.
- Uma tarefa de mídia por vez, mesmo com vários agentes.
- `/usage` mostra o consumo.

Referências: [modelos](https://code.claude.com/docs/en/model-config) e [agentes](https://code.claude.com/docs/en/sub-agents).
