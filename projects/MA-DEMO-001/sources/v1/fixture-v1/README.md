# Mangá Atlas Studio — Fixtures audiovisuais V1

**Este pacote é um conjunto de arquivos de TESTE, não um vídeo final para publicar.**

## Vídeos

| Arquivo | Função | Formato |
|---|---|---|
| `videos/01_fonte_horizontal_16x9.mp4` | Vídeo-base narrado com cinco cenas identificáveis (inclui uma conclusão sintética) | 1920×1080, H.264/AAC, 24 fps |
| `videos/02_corte_derivado_9x16_legendas.mp4` | Recorte real de 20,5 s retirado do vídeo-base, com reenquadramento, CTA e legendas de exemplo | 1080×1920, H.264/AAC |
| `videos/03_vertical_original_9x16_fonte.mp4` | Segundo roteiro, vertical NATIVO, não derivado do horizontal; sem legendas | 1080×1920, H.264/AAC |
| `videos/04_vertical_original_9x16_legendado.mp4` | Exemplo de edição do vídeo vertical nativo com legendas | 1080×1920, H.264/AAC |
| `videos/05_intro_referencia_16x9.mp4` | Vinheta DEMONSTRATIVA de 3,1 s com logo e áudio sintético original | 1920×1080 |
| `videos/06_tela_final_referencia_16x9.mp4` | Tela final demonstrativa de 8 s; não possui interatividade | 1920×1080 |

## Cenários de teste

**A — Longo para cortes verticais:** importe `01_fonte_horizontal_16x9.mp4`. Solicite ao Codex identificar o trecho de *Yuru Camp* e coleção, reenquadrar, gerar legendas e CTA e comparar com `02_corte_derivado_9x16_legendas.mp4`. O manifesto em `docs/cut_manifest.json` contém o trecho de referência.

**B — Vídeo nativo vertical:** importe `03_vertical_original_9x16_fonte.mp4`, gere automaticamente as legendas e compare com `04_vertical_original_9x16_legendado.mp4`.

**C — Inserção de intro/outro:** use as composições existentes do Remotion ou os vídeos 05 e 06 como placeholders. Verifique cortes, níveis de áudio, fades, tempo total e áreas de vídeo sugerido.

**D — Transcrição:** compare o resultado do ASR ao roteiro em `docs/texto_narracao.md` e `captions/demo_legendas.srt`, corrigindo nomes de obras. É narração por eSpeak (voz sintética PT-BR), com limitações de naturalidade e pronúncia.

**E — QA:** execute `python scripts/validar_fixtures.py` com FFprobe instalado. Revise manualmente frames, áudio, cortes, segurança visual das legendas e qualquer tremor.

## Origem e direitos

- A logo foi obtida dos arquivos que o usuário forneceu ao projeto.
- As capas são mockups geométricos **inventados para testes**. **Não representam as capas oficiais de Bocchi the Rock! nem Yuru Camp**.
- O áudio foi gerado localmente com uma voz PT-BR sintética e notas originais de demonstração.
- Não há gravações reais dos mangás nem reconhecimento automático de fala já executado.
- Os timestamps por palavra são **estimativas do roteiro**; não são alinhamento forçado de áudio real.
- Não utilizar este fixture como conteúdo publicado.

## Integração sugerida ao projeto Remotion

Copie a pasta `videos` para `public/footage/fixtures/manga-atlas-demo/` dentro do repositório. Mantenha os manifests e a transcrição em `projects/MA-DEMO-001/`. Não sobrescreva vídeos brutos nem renderizações anteriores. Reutilize as composições existentes. Evite copiar arquivos gigantes para controle de versão: utilize Git LFS, pasta ignorada pelo Git ou armazenamento local de mídia, conforme o workflow.

Para testar uma função nova, faça o Codex editar **a fonte** (01 ou 03), não apenas apresentar o arquivo de demonstração já legendado (02 ou 04).
