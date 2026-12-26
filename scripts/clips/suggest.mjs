import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { parseCaptionFile } from '../../src/features/captions/utils/caption-utils.mjs';
import { rankCandidates } from '../../src/features/clip-extraction/utils/rank-candidates.mjs';
import { inferCaptionFormat } from '../lib/transcript.mjs';

const args = process.argv.slice(2);
const value = (name) => { const index = args.indexOf(`--${name}`); return index < 0 ? null : args[index + 1]; };
const project = value('project');
const captions = value('captions');
if (!project || !captions || !/^[a-z0-9][a-z0-9_-]{1,63}$/i.test(project)) {
  console.error('Uso: npm run shorts:suggest -- --project <id> --captions <legenda-do-master.srt>'); process.exit(2);
}
if (!existsSync(captions)) throw new Error(`Legenda não encontrada: ${captions}`);
const segments = parseCaptionFile(readFileSync(captions, 'utf8'), inferCaptionFormat(captions));
const candidates = rankCandidates(segments, { maxSeconds: 60 });
const output = resolve('projects', project, 'qa', 'short-candidates.json');
mkdirSync(dirname(output), { recursive: true });
writeFileSync(output, `${JSON.stringify({ status: 'proposto; conferir fala e imagem antes de aprovar', candidates }, null, 2)}\n`, 'utf8');
for (const item of candidates) console.log(`${(item.startMs / 1000).toFixed(2)}–${(item.endMs / 1000).toFixed(2)} s (${item.score}) ${item.text}`);
console.log(`${candidates.length} candidato(s) em ${output}`);
