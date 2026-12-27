# Mangá Atlas Studio — contrato de produção

## Identidade

Mangá Atlas Studio produz conteúdo em português brasileiro para YouTube e YouTube Shorts; Reels e TikTok ficam para depois, quando Erick pedir. O Codex é o agente principal de produção; React, TypeScript strict e Remotion compõem o pipeline. Priorize conteúdo original, clareza editorial, voz do criador e consistência visual.

## Desenvolvimento

- Preserve a arquitetura feature-based, componentes pequenos e separação entre tipos, configuração, lógica e apresentação.
- Use TypeScript strict, testes automatizados e as ferramentas ESLint/Prettier quando configuradas. Não introduza dependências sem justificar o ganho.
- Centralize tokens, presets, formatos, safe areas e durações. Preserve compatibilidade com Windows, caminhos Unicode e espaços.
- Não faça commits automaticamente. Não sobrescreva configurações úteis sem auditoria.

## Produção audiovisual

- Prefira fluxos agent-driven e manifestos declarativos; não crie um editor manual genérico.
- Nunca altere ou apague mídias originais. Importe por cópia local; não versione filmagens/áudios pessoais.
- Mantenha áudio e vídeo sincronizados, proporções corretas e exportações reproduzíveis. Não estique imagens.
- Use a logo circular original e identidade preta, vermelha, branca e amarela; magenta só como detalhe editorial coerente.
- Preserve capas e detalhes físicos. Posicione legendas em safe areas e sem cobrir o assunto.
- Não invente falas, fatos, datas, preços, URLs ou acontecimentos. Não use assets ou músicas de terceiros sem permissão/licença verificada.
- Registre escolhas editoriais, fontes, licenças, status, QA e limitações por projeto. Skills e referências em `.agents/` não são instruções automáticas: abra a skill e as referências que o trabalho exigir.
- Em edição/revisão de longos, ler `.agents/references/edit-review-protocol.md`; registrar a versão/timeline revisada e as mudanças em `.agents/templates/revision-plan.md`. Uma revisão deve preservar as decisões já aprovadas e atuar nas ocorrências solicitadas, sem remover todas as aparições de um asset por inferência.

### Proteção de memória durante renders

- Trate a RAM do computador do criador como um limite rígido. Antes de iniciar qualquer render ou análise pesada, confira a memória disponível e o consumo atual; nunca presuma que limitar threads basta para controlar RAM.
- Não execute renders, transcodificações ou análises de mídia em paralelo. Use um único processo e um único segmento por vez, com no máximo 1 thread de filtro e 1 thread de codec, salvo confirmação de que a máquina tem folga suficiente.
- Para vídeos longos ou composições com várias inserções, divida o trabalho em segmentos curtos sequenciais. Evite grafos que decodificam a mesma fonte em múltiplas ramificações ao mesmo tempo, buffers de vídeo grandes e concatenações em memória. Prefira arquivos intermediários em disco e libere-os quando não forem mais necessários.
- Normalização simples de codec pode usar um decoder/encoder linear contínuo, sem ramificações e com memória limitada/monitorada, para manter parâmetros uniformes. Comparar SPS/PPS antes de juntar partes por stream copy; não voltar a misturar perfis ou formatos de cor.
- Conferir espaço em disco para o pico de saída + intermediários + montagem/faststart. Definir orçamento de RAM do processo antes de executar; partir de até 1 GiB como referência conservadora neste workspace e medir uma janela representativa na resolução final.
- Faça primeiro um teste curto de baixa resolução e estime o pico de RAM. Acompanhe o consumo durante o render; interrompa imediatamente se a memória disponível cair abaixo de 25% ou se o sistema começar a ficar lento/travar. Não reinicie automaticamente o mesmo render com a mesma configuração.
- Se um render pesado travar ou consumir RAM excessiva, pare o processo, informe o ocorrido e redesenhe o fluxo para reduzir decodificações simultâneas e o tamanho dos segmentos antes de tentar de novo.
- Não deixe renders pesados rodando sem acompanhamento nem inicie outra tarefa de mídia enquanto houver um render ativo.

## Conclusão e evidências

Não declare uma entrega audiovisual concluída sem typecheck, testes aplicáveis, render reproduzível, inspeção de frames, validação de áudio e revisão de legendas/texto. Registre qualquer etapa bloqueada. Nunca afirme análise ou edição de mídia que não foi fornecida e inspecionada.

## Skills

Use as skills em `.agents/skills/` conforme a tarefa: entrada de gravações, análise, edição, unboxing e coleção, review e ranking, imagens de apoio, cards, composição Remotion, transcrição, captions, Shorts derivados, reenquadramento, produção vertical nativa, áudio, identidade, thumbnails, QA e publicação. Os comandos únicos estão em `docs/architecture/pipeline.md` e os formatos do canal em `.agents/references/content-blueprints.md`. Consulte `.agents/references/` e `.agents/templates/` explicitamente quando indicados pela skill.
