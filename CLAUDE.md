# Mangá Atlas Studio

@AGENTS.md

## Fluxo de produção

- Leia as skills relevantes em `.agents/skills/`.
- Consulte `.agents/references/editing-standard.md`.
- Preserve a identidade visual Mangá Atlas.
- Produza primeiro o vídeo horizontal 16:9.
- Gere Shorts 9:16 a partir do master revisado.
- Preserve as mídias originais.
- Respeite os limites de RAM definidos em AGENTS.md.
- Renderize sequencialmente e valide os arquivos exportados.
- Não faça commit ou push sem autorização.

## Modelos

- Siga `docs/architecture/model-usage.md`: Sonnet executa; Opus planeja e resolve o que for difícil.

## Plugin oficial do Remotion

- `AGENTS.md` e as skills em `.agents/skills/` têm prioridade sobre as skills do plugin `remotion`. Em caso de divergência, siga as do projeto.
- Use o plugin como apoio para código Remotion: animação, Studio e documentação.
- Mantenha as regras do projeto para transcrição, legendas, manifestos e render.
- A mesma prioridade vale para a skill `motion-design` (LottieFiles) em `.claude/skills/`: siga antes `.agents/references/motion-review.md`. Avaliação de outras ferramentas: `docs/architecture/external-tools.md`.
