# MA-DEMO-001 — Fixture audiovisual migrada

Projeto de demonstração para exercitar os fluxos do Mangá Atlas Studio com os materiais de `Manga_Atlas_Fixtures_Audiovisuais_V1`.

> **Fixture sintética, não publicável.** Vídeos, capas e narração são gerados para teste. As marcações de palavras da referência são estimadas; não representam alinhamento real da fala. A transcrição local Whisper também precisa de revisão e não deve substituir o roteiro validado.

## Organização

- `sources/v1/fixture-v1/`: documentação, script de validação, logo, imagens de referência e arquivos de legenda originais, copiados byte a byte.
- `sources/v1/manifest.json`, `cut_manifest.json` e `texto_narracao.md`: cópias de trabalho dos manifestos e roteiro.
- `public/footage/MA-DEMO-001/fixtures/videos/`: seis vídeos originais de fixture, importados sem alteração.
- `captions/source-fixture/`: SRT, VTT e timestamps estimados fornecidos com a fixture.
- `MA-DEMO-001-DERIVED/`: pipeline de vídeo horizontal derivado, com dois candidatos aguardando aprovação editorial.
- `MA-DEMO-001-NATIVE/`: pipeline vertical nativo independente, com transcrição local aguardando revisão.

## Fluxos executados

Vídeo derivado:

```powershell
npm run shorts:from-video -- --project MA-DEMO-001-DERIVED --input public/footage/MA-DEMO-001/fixtures/videos/01_fonte_horizontal_16x9.mp4 --transcript projects/MA-DEMO-001/captions/source-fixture/demo_legendas.srt --parent-id MANGA-ATLAS-DEMO-001
```

Vídeo vertical nativo (Whisper local requer `MA_WHISPER_MODEL` configurado):

```powershell
npm run vertical:from-video -- --project MA-DEMO-001-NATIVE --input public/footage/MA-DEMO-001/fixtures/videos/03_vertical_original_9x16_fonte.mp4 --preset short-unboxing --caption-preset unboxing
```

Os candidatos e o manifesto nativo ficam pendentes para revisão. Nenhum vídeo foi publicado nem marcado como aprovação editorial.

## Evidência da migração

Consulte `qa.md` e `status.json`. O relatório inclui hashes SHA-256 comparados entre os materiais da fixture e suas cópias antes da remoção do diretório de origem.
