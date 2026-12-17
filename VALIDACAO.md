# Verificações de qualidade

## Check 0 — Estático
- Confirmar os arquivos de logo, referência e roteiros.
- Garantir que os arquivos de `references` não entram nas composições publicadas.
- Validar JSON de package e manifestos.
- Confirmar que importações ficaram em `public/footage/<id>` e não alteraram os originais.
- Confirmar que `references/` não entra nas composições publicadas.

## Check 1 — Build
```powershell
npm install
npm run typecheck
npm run manifest:check
npm run list
```

## Check 2 — Preview e renders
```powershell
npm run studio
npm run render:intro
npm run render:outro
npm run render:unboxing-demo
npm run render:unboxing-vertical
npm run render:unboxing-news
npm run render:unboxing-shorts
```

Após importar material, gere os artefatos locais de revisão:

```powershell
npm run footage:contact-sheets -- --project MA-YT-001-importados
npm run footage:inspect-audio -- --project MA-YT-001-importados
```

## Check 3 — Audiovisual (Codex)
- Verificar espaço seguro, tamanho de fonte, legibilidade e identidade.
- Inspecionar frames 0/25/50/75/100 da intro.
- Sincronizar fala real com b-roll real.
- Revisar folha de contato e relatório de metadados de cada mídia.
- Verificar áudio, clipping, cortes, silêncio e pausas.
- Criar thumbnails originais a partir de fotos próprias.
- Garantir que não há material de terceiros usado sem autorização.

O teste de codificação e reprodução real não está comprovado até execução local.
