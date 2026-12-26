# Mangá Atlas — YouTube Studio (Starter)

Projeto **independente e não destrutivo** para usar com Codex + Remotion no Windows.

## Estado do pacote

**É uma base de templates e demonstração**, não um editor final nem um vídeo de unboxing montado.
Não contém gravações reais, áudio narrado ou músicas. Os dois prints do Instagram são **referências**, não elementos inseridos nos vídeos.

## Requisitos

- Node.js 22+ (preferencialmente LTS)
- Windows 11 / PowerShell (ou qualquer plataforma com Node)
- espaço em disco para renders e vídeos originais

## Como começar

```powershell
cd Manga_Atlas_YouTube_Studio_Starter
npm run preflight
npm install
npm run typecheck
npm run manifest:check
npm run list
npm run studio
```

Abra o Remotion Studio no endereço local exibido pelo terminal. As composições se dividem em **Identidade** e **Templates**.

## Renderizações

```powershell
npm run render:intro
npm run render:bumper
npm run render:outro
npm run render:unboxing-demo
npm run render:short-demo
```

A pasta `out/` é gerada durante a exportação. O template de unboxing também tem composição vertical `UnboxingDemo9x16`.

## Editar vídeos reais

Os vídeos longos, Shorts e cards usam comandos únicos, descritos em [docs/architecture/pipeline.md](docs/architecture/pipeline.md):

```powershell
npm run long -- MA-ID check
npm run analyze -- MA-ID
npm run cards -- MA-ID
npm run thumbnail -- MA-ID
npm run shorts -- MA-ID preview
```

O uso de Opus e Sonnet por etapa está em [docs/architecture/model-usage.md](docs/architecture/model-usage.md).

Requer Python 3.12 com Pillow, NumPy e faster-whisper, além do FFmpeg no PATH.

## Organização de arquivos

```
Manga_Atlas_YouTube_Studio_Starter/
  references/                   # Logo e capturas fornecidas; uso editorial de referência
  public/brand/                 # Logo circular com transparência externa
  public/footage/               # Vídeos originais do celular (não versionar)
  public/audio/private/         # Voz e trilhas licenciadas (não versionar)
  projects/                     # Briefings, roteiros e plano editorial
  src/components/               # Componentes reutilizáveis de marca
  src/compositions/             # Intro, outro, cards, demonstrações
  src/data/                     # Manifestos de cenas
  src/theme/                    # Paleta e tipografia
  AGENTS.md                     # Regras permanentes para Codex
  PROMPT_CODEX.md               # Instrução de implementação por fases
```

## Importando imagens reais para o unboxing

Passe os arquivos originais locais ao script de importação. Ele copia os vídeos sem substituir arquivos e registra os metadados de vídeo e áudio do ffprobe, sem upload remoto:

```powershell
npm run footage:import -- --project MA-YT-001-importados -- C:\caminho\take-01.mp4 C:\caminho\take-02.mov
```

Os arquivos copiados ficam em `public/footage/MA-YT-001-importados/`, ignorados pelo Git. O relatório técnico fica ao lado da mídia. O Codex usa esse relatório e as gravações para propor takes, ajustar `projects/MA-YT-001-importados/manifest.json`, sincronizar overlays e renderizar. A importação não decide cortes nem altera os originais.

Depois da importação, gere folhas de contato e medições objetivas de nível de áudio para revisão:

```powershell
npm run footage:contact-sheets -- --project MA-YT-001-importados
npm run footage:inspect-audio -- --project MA-YT-001-importados
```

Os arquivos ficam em `out/qa/<id>/`. A medição não substitui a escuta; normalização e redução de ruído continuam condicionadas à revisão do áudio.

O manifesto é a fonte dos segmentos de cena. Ajuste os intervalos com base no material real; a demo sem mídia continua identificada como storyboard e não deve ser publicada.

## Integração com Mangá Atlas Studio

Se você já tem um monorepo Mangá Atlas Studio, não misture duas instalações independentes sem auditar a estrutura. Use este pacote como referência e peça ao Codex para migrar as composições e tokens de tema para o módulo Remotion já existente, preservando AGENTS e templates atuais.

## Boas práticas

- Preserve os arquivos originais; trabalhe com cópias organizadas.
- Use fotos e vídeos próprios de mangás sempre que possível.
- Não reutilize imagens de terceiros sem avaliar direitos de uso.
- Fontes são fallbacks do sistema; defina fontes abertas licenciadas localmente se precisar de consistência rigorosa.
- A referência da logo tem **150x150 px**. O asset circular em `public/brand/` é preservado como asset de compatibilidade, não um vetor real.
- A tela final é cenário visual; os cartões interativos são colocados posteriormente no YouTube Studio.

## Limites da validação

Typecheck, listagem, Studio e renders só são considerados validados após execução e inspeção local. Consulte `VALIDACAO.md` e o checklist de cada projeto.

## Padrões e referências de produção

O fluxo reutilizável de edição e revisão está em [edit-review-protocol.md](.agents/references/edit-review-protocol.md), com [plano de revisão](.agents/templates/revision-plan.md), [validação técnica de exportação](.agents/references/media-export-validation.md) e [dados genéricos de referência](.agents/references/production-reference-data.json). As skills em `.agents/skills/` apontam para esses procedimentos.

Projetos reais com IDs `MA-20…`, transcrições, mídias e referências fotográficas permanecem locais e ignorados pelo Git. O repositório público mantém código reutilizável, skills, documentação, dados genéricos e demos sintéticas; não inclui os arquivos pessoais de produção.
