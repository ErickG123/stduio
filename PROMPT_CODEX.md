# PROMPT PARA CODEX — Montar o pipeline de produção do Mangá Atlas

> Documento histórico: foi o pedido que deu origem ao projeto. O fluxo atual está em [docs/architecture/pipeline.md](docs/architecture/pipeline.md).

Você recebeu um starter Remotion para produção de vídeos do canal Mangá Atlas.

## Objetivo
Transformar o starter em um fluxo de edição orientado por agente, para vídeos de coleção/unboxing, shorts, notícias, análises e recomendações. O criador grava no celular e fornece material; o Codex edita e o Remotion renderiza. **Não construa um editor de timeline manual**.

## FASE 0 — Auditoria
1. Leia `AGENTS.md`, `README.md` e os três arquivos em `references/`.
2. Revise código e versões existentes e confira a versão atual oficial do Remotion.
3. Se executar dentro de um monorepo existente, identifique pacotes relevantes e não sobrescreva outros projetos.
4. Rode instalação, typecheck e `npm run list`. Documente limitações sem afirmar testes não realizados.

## FASE 1 — Design system
1. Implementar tokens centralizados de cor, tipografia e espaçamento.
2. Ajustar uso da logo circular sem moldura, preferindo asset oficial de maior resolução se fornecido.
3. Criar variantes visuais: `colecao` (menos efeitos), `news` (mais impacto), `shorts` (alto contraste).
4. Adicionar lower third configurável por obra, volume, editora, título.
5. Padronizar intro, bumpers, cartelas, overlays, legenda e end screen.

## FASE 2 — Pipeline de vídeos reais
1. Criar projeto por vídeo em `projects/<id>` com `briefing.md`, `manifest.json`, `script.md` e `status.json`.
2. Criar importação local **sem upload remoto** dos vídeos gravados pelo celular para `public/footage/<id>` ou diretório local configurado.
3. Fazer inspeção de metadados com `ffprobe`/ferramenta equivalente e registrar FPS, duração, codec, orientação, canais de áudio.
4. Identificar tomadas e sugerir cortes. Os cortes devem preservar a fala natural e a continuidade; não inventar material.
5. Criar timeline declarativa por cenas com start/end, sobreposições, áudio, lower thirds e transições.
6. Adicionar normalização de áudio controlada, redução de ruído apenas se necessária, trilha com licença documentada e legendas revisáveis.
7. Criar composições finais de YouTube 1920×1080 e Shorts 1080×1920.
8. Exportar H.264 MP4 e manter previews; gerar contact sheet e relatório de QA.

## FASE 3 — Primeiro vídeo: importados
Use `projects/MA-YT-001-importados/briefing.md`.
Roteiro orientador: apresentação de Erick e do Mangá Atlas, Bocchi the Rock! v2, Yuru Camp v17–19, mostrar coleção japonesa 1–19, encerramento e CTA. Ajustar só com base no material real disponível.

## FASE 4 — Publicação
Preparar `youtube-metadata.md` com título, descrição, hashtags (máx. 5), capítulos quando fizer sentido e thumbnail sugerida. Não publicar sem confirmação do usuário.
Lembrar que a end screen renderizada contém apenas cenário e espaços: elementos interativos são colocados no YouTube Studio.

## FASE 5 — Verificação
- Validar TypeScript e listagem de composições.
- Renderizar previews em resolução reduzida, inspecionar frames e corrigir recortes.
- Renderizar a versão final e verificar se o arquivo reproduz sem erros.
- Conferir áudio (silêncios, clipping, inteligibilidade, transições).
- Documentar licenças de assets e riscos de copyright.
- Entregar caminhos, status, pendências e comando de render.

## Expectativa de entrega
Um pipeline sustentável, modular e efetivamente testado, que permita iniciar vídeos futuros mudando apenas roteiro, material bruto e manifesto.
