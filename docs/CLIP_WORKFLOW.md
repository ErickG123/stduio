# Workflow: derivados e verticais nativos

> Shorts novos derivados de um master usam [o fluxo único](architecture/pipeline.md) (`npm run shorts`). Este documento descreve o fluxo anterior em Remotion e o vertical gravado nativamente.

## Estado e limites

Este workflow gera candidatos a partir de transcrição e sinais objetivos de FFmpeg. A pontuação é heurística, não compreensão semântica/visual automática. Um candidato só é editorialmente aproveitável depois de conferir texto, áudio e frames reais. Sem modelo local configurado, importe SRT/VTT/JSON; nenhuma API remota é chamada.

## Importar e analisar um vídeo horizontal

```powershell
npm run shorts:from-video -- --project MA-001 --input "C:\media\video original.mp4" --transcript "C:\media\revisao.srt" --parent-id video-yt-123
```

O script copia sem sobrescrever para `public/footage/<project>/`, calcula SHA-256, confere decode, lê streams/FPS/dimensão/duração, mede volume/silêncio, sinaliza mudanças de cena e gera contact sheet. Transcrição local usa `whisper-cli` se `MA_WHISPER_MODEL` apontar para um modelo whisper.cpp local; idioma padrão é PT. Os artefatos ficam em `projects/<id>/sources`, `captions`, `clips`, `raw`, `renders` e `out/<id>/qa`.

Importar captions existentes não é ASR. O fluxo mantém original/revisada, JSON, SRT e VTT; timestamps são convertidos para relativos ao corte sem estimar alinhamento por palavra. O glossário corrige aliases configurados exatos e marca baixa confiança para revisão.

## Revisar candidatos

Cada `projects/<id>/clips/clip-*/clip-manifest.json` contém range de origem, texto literal, rationale, score heurístico, dependências de contexto, modo de crop, captions e metadados por plataforma. Manifestos começam como `proposed`, sem publicação. Compare frames da contact sheet, inspecione fala e confirme que o corte funciona sem contexto externo. Até validar o assunto, crop dinâmico cai para fundo desfocado; keyframes de foco manual podem ser editados no manifesto.

Marque a aprovação editorial somente depois da revisão:

```powershell
npm run shorts:approve -- --project MA-001 --clip clip-01 --reviewer Erick
npm run shorts:render -- --project MA-001 --clip clip-01
```

O render H.264/AAC sai em `projects/<id>/renders/`. A URL do vídeo pai fica null salvo se fornecida e verificada; a ligação de vídeo relacionado do YouTube continua sendo feita no Studio.

## Padrão visual e campanha de lançamento

Consultar `.agents/references/editing-standard.md` e o guia de captions. Shorts usam margens simétricas para centralizar título/legendas/CTA no eixo real do quadro, sem logo solta no topo. Quando o crop reserva espaço superior, manter o nome completo da obra e o tema menor durante a fala; não preencher a saída de um objeto com capa sem relação com o assunto. No encerramento, a marca integra um bloco compacto com chamada principal, pergunta e engajamento.

Quando os cortes acompanham uma estreia, preencher `.agents/templates/release-plan.md`. Um teaser antes e dois temas diferentes depois é uma opção editorial a aprovar por projeto. Antes, mostrar apenas a data/hora fornecida pelo criador; depois, direcionar à review, conferindo sua publicação antes do post. Calendário local não equivale a upload ou agendamento no YouTube.

## Vertical gravado nativamente

```powershell
npm run vertical:from-video -- --project MA-002 --input "C:\media\vertical.mov" --transcript "C:\media\vertical.srt" --preset short-unboxing
```

Esse fluxo valida orientação retrato, usa manifesto e composição próprios, gera captions e não depende de vídeo pai nem CTA para vídeo completo. Revise o manifest nativo e marque `approval: "approved"` antes de `npm run vertical:render -- --project MA-002`.

Presets nativos: `news`, `recommendation`, `short-unboxing`, `novelties`, `narrated-reel`. Cada plataforma pode usar sua margem de segurança configurada em `src/features/captions/config/presets.ts`.

## Roteiro e mídia

- Source paths em manifestos apontam para cópias em `public/footage`, ignoradas pelo Git.
- `parentVideoId` é um identificador de rastreio informado pelo projeto, não URL presumida.
- Frame contact sheet e medidas de áudio são sinais; escuta e aprovação continuam necessárias.
- Áudio original segue no vídeo. O pipeline não aplica denoise/normalização automaticamente.
- Não há upload/publicação pelo orquestrador.
- Masters de publicação são 1080×1920 H.264/AAC. Préviews de QA ficam em `out/<id>`.
