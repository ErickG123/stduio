# Formatos e safe areas

## Masters

- YouTube horizontal: 1920×1080, 16:9, H.264/AAC.
- Shorts: 1080×1920, 9:16, H.264/AAC. Hoje, só para o YouTube.
- Não estique mídia. Prefira crop revisado, blurred background ou card editorial se o crop esconder o assunto.

## Entrega de captions por formato

- **Shorts 9:16:** legendas ficam embutidas no render seguindo `.agents/references/caption-style-guide.md`; painel só nos momentos escolhidos e encerramento animado da marca, conforme `editing-standard.md`.
- **YouTube horizontal 16:9:** manter o vídeo editado sem legendas queimadas. Entregar a transcrição revisável em `.md` e captions sincronizadas em `.srt` (e `.vtt` quando útil) como arquivos separados para inserir no painel Legendas do YouTube Studio depois do upload.
- Conferir sincronização, idioma, acentos, nomes próprios e cues antes de entregar os sidecars. Não afirmar que legendas foram enviadas ou configuradas no Studio quando apenas os arquivos foram preparados.

## Safe area

Os limites variam por rede, UI, tamanho de tela e modo de publicação. Os presets em `src/features/captions/config/presets.ts` são margens conservadoras e configuráveis, não uma garantia universal. Ative o overlay de depuração e revise cada plataforma.

- Evite topo, rodapé e coluna de ações à direita em vertical.
- Mantenha captions e cards afastados de capas, lombadas, mãos e rostos.
- Revise com uma simulação visual aproximada das UIs; não apresente a simulação como captura oficial.
