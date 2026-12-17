# Auditoria inicial de governança e produção

**Data:** 2026-12-17
**Base examinada:** checkout local `studio`, antes da criação da governança V2/V3.

## Estado encontrado

- A raiz continha um `AGENTS.md` voltado ao starter Remotion, sem a estrutura profissional de skills pedida nesta evolução.
- Não havia `.agents/`, `.codex/`, CI configurada, nem diretório `docs/`.
- A arquitetura Remotion era organizada em `src/components`, `src/compositions`, `src/data`, `src/root` e `src/theme`.
- Havia um template demonstrativo de unboxing horizontal e vertical e um Short demonstrativo. Não havia `src/features/vertical/`, extração de clipes, manifesto de Short, provedor de transcrição, sistema de captions, SRT/VTT ou testes.
- Havia ingestão local com ffprobe e scripts de inspeção/contact sheet adicionados na fase anterior; não cobriam projetos de cortes nem transcrição.
- `ffmpeg`, `ffprobe` e `whisper-cli` estão disponíveis no ambiente. Não foi encontrado modelo Whisper local; os módulos Python `whisper` e `faster_whisper` também não estavam instalados.
- A versão do Remotion e de `@remotion/captions` instalada nesta sessão é 4.0.550; a API `Caption`, `createTikTokStyleCaptions`, `serializeSrt` e `serializeVtt` foi conferida nos tipos instalados.
- O projeto MA-YT-001 não contém filmagens, voz ou trilha.

## Auditoria V2 fornecida pelo briefing

O briefing mencionava `docs/CLIP_WORKFLOW.md` e `src/features/vertical/`, mas ambos estavam ausentes no checkout. Nenhum componente ou teste V2 foi sobrescrito; a implementação começa como novos módulos feature-based.

## Restrições observadas

- A revisão editorial real, a confirmação de enquadramento em takes reais e a escuta de voz dependem de mídia fornecida.
- A transcrição local exige um arquivo de modelo compatível com whisper.cpp; este ambiente não tinha um modelo disponível. Não será feita chamada de API sem configuração explícita.
- Pesquisa visual de canais externos é registrada separadamente; itens sem acesso audiovisual direto não recebem timestamps alegadamente observados.
