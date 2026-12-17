# Governança de agentes

`AGENTS.md` raiz define contrato de linguagem, código, assets, produção e conclusão. Skills em `.agents/skills/<nome>/SKILL.md` seguem frontmatter `name`/`description` e são descobertas como skills locais do repositório pelo Codex. Os arquivos de referência/template são contextos explícitos, não regras autocarregadas; cada skill os referencia quando necessário.

Roteiro: identifique tarefa e mídia → leia a skill correspondente e referência → consulte brief/manifesto → execute comandos de validação → registre decisões, pendências e evidências em relatório/status. Para editar mais de um domínio, use as skills específicas de edição, captions, identidade, áudio e QA sem duplicar regras do AGENTS.

Validar descoberta/estrutura com `npm run agents:check`. Não publicar nem commitar automaticamente.
