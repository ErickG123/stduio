# Pipeline audiovisual

## Camadas

- `src/features/clip-extraction`: seleção candidata e ranking heurístico de janelas de transcrição.
- `scripts/pipeline`: fluxo atual de longos e Shorts, com inspeção e validação por FFprobe/FFmpeg; ver [pipeline.md](pipeline.md).
- `src/features/captions`: tipos, provedor, glossário, presets, safe areas, componentes compartilhados e utilitários SRT/VTT.
- `src/features/vertical`: schemas/crops, DerivedShort9x16 e NativeVertical9x16.
- `src/compositions`: identidade, templates horizontais e vitrines de componentes.
- `scripts/`: ingestão local, transcrição local, manifestos, aprovação e renders reprodutíveis.
- `projects/<id>`: source manifests, raw references, captions, candidate clips, approvals, QA e renders.
- `public/footage/<id>`: mídia copiada, fora do Git.
- `out/<id>`: reports, sheets e props temporários de render.

## Limites explícitos

FFmpeg detecta níveis, silêncio, streams e mudanças de cena; isso não identifica sozinho livros, capas nem semântica. O ranking examina texto/timestamps, não faz análise multimodal. Sem modelos locais, aceite transcript importado. Revisão de cortes e foco é exigida antes do render aprovado.

## Presets

`src/theme/edit-presets.ts` seleciona visual, caption, intro, outro, transições e CTA para unboxing, review, news, shorts derivados e vertical original. `@remotion/captions` é pinned em versão alinhada ao Remotion.
