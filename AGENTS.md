# Mangá Atlas Studio — contrato de produção

## Identidade

Mangá Atlas Studio produz conteúdo em português brasileiro para YouTube, YouTube Shorts, Instagram Reels e TikTok. O Codex é o agente principal de produção; React, TypeScript strict e Remotion compõem o pipeline. Priorize conteúdo original, clareza editorial, voz do criador e consistência visual.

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

## Conclusão e evidências

Não declare uma entrega audiovisual concluída sem typecheck, testes aplicáveis, render reproduzível, inspeção de frames, validação de áudio e revisão de legendas/texto. Registre qualquer etapa bloqueada. Nunca afirme análise ou edição de mídia que não foi fornecida e inspecionada.

## Skills

Use as skills em `.agents/skills/` conforme a tarefa: composição Remotion, edição, transcrição, captions, Shorts derivados, produção vertical nativa, áudio, identidade, QA e publicação. Consulte `.agents/references/` e `.agents/templates/` explicitamente quando indicados pela skill.
