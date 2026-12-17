# QA — Migração da fixture V1

## Integridade da migração

- 6 de 6 vídeos copiados para `public/footage/MA-DEMO-001/fixtures/videos/` com SHA-256 idêntico à origem.
- 14 de 14 arquivos não audiovisuais copiados para `sources/v1/fixture-v1/` com SHA-256 idêntico à origem.
- Manifesto, manifesto de corte, roteiro, assets, estilos de legenda, imagens de referência, README, prompt e script de validação preservados.
- Originais de vídeo não foram modificados.
- A pasta original V1 foi removida após as verificações de hash; os materiais migrados seguem preservados.
- Validador fornecido pela fixture: 6 arquivos válidos; 0 falhas (1920x1080, 1080x1920 e durações conforme o manifesto da fixture).

## Pipelines executados

- Horizontal derivado: decodificação passou; áudio medido (pico -2.1 dB); proporção validada; mudança de cenas detectada como sinal; SRT importado; 2 candidatos gerados. Ambos aguardam revisão visual/editorial. Nenhum render final foi aprovado.
- Vertical nativo: decodificação passou; áudio medido (pico -3.9 dB); proporção 9:16 validada; transcrição Whisper local completou com timestamps por palavra. A fala é sintética e o reconhecimento tem erros evidentes; requer correção humana. Manifesto aguarda aprovação.
- Publicação: não realizada.

## Limites da aprovação

Os MP4s são fixtures sintéticas. Esta verificação cobre migração, leitura, análise e transcrição técnica, mas não certifica qualidade editorial nem qualidade visual de conteúdo real. A transcrição ASR não foi aceita como legenda revisada. Os renders dos candidatos permanecem condicionados à aprovação editorial e à revisão visual do enquadramento e legendas.
