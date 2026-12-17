import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
const required = [
  'public/brand/manga-atlas-logo-circular.png',
  'references/logo-original.webp',
  'references/posts-instagram-1.webp',
  'references/posts-instagram-2.webp',
  'src/index.ts', 'src/root/RemotionRoot.tsx', 'AGENTS.md', 'PROMPT_CODEX.md',
  'projects/MA-YT-001-importados/status.json', 'projects/MA-YT-001-importados/manifest.json',
  'projects/MA-YT-001-importados/script.md', 'projects/MA-YT-001-importados/sources.md',
  'projects/MA-YT-001-importados/decisions.md', 'projects/MA-YT-001-importados/checks.md',
];
const missing = required.filter((r) => !existsSync(join(process.cwd(), r)));
for (const p of required) console.log((missing.includes(p) ? 'MISSING' : 'OK') + ' ' + p);
const status = JSON.parse(readFileSync('projects/MA-YT-001-importados/status.json', 'utf8'));
if (status.render_validated !== false) throw new Error('Starter status erroneously claims final render validation.');
JSON.parse(readFileSync('projects/MA-YT-001-importados/manifest.json', 'utf8'));
JSON.parse(readFileSync('package.json', 'utf8'));
if (missing.length) process.exitCode = 1;
else console.log('Preflight OK. npm/typecheck/render still require dependencies and actual media.');
