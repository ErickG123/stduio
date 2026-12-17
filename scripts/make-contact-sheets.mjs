import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

const args = process.argv.slice(2);
const index = args.indexOf('--project');
const id = index >= 0 ? args[index + 1] : undefined;
const outputIndex = args.indexOf('--output');
const outputDirArg = outputIndex >= 0 ? args[outputIndex + 1] : undefined;
if (!id || !/^[a-z0-9][a-z0-9-]{1,63}$/i.test(id)) {
  console.error('Uso: npm run footage:contact-sheets -- --project MA-YT-001-importados');
  process.exit(2);
}
const inputDir = resolve('public/footage', id);
const report = join(inputDir, 'ingest-report.json');
if (!existsSync(report)) throw new Error(`Relatório de importação não encontrado: ${report}`);
const { files = [] } = JSON.parse(readFileSync(report, 'utf8'));
const outDir = outputDirArg ? resolve(outputDirArg) : join(resolve('out/qa', id), 'contact-sheets');
mkdirSync(outDir, { recursive: true });
const failures = [];

for (const media of files) {
  const input = join(inputDir, media.file);
  const output = join(outDir, `${basename(media.file, extname(media.file))}-contact.jpg`);
  const duration = Number(media.durationSeconds);
  if (!existsSync(input) || !Number.isFinite(duration) || duration <= 0) {
    failures.push(`Mídia ausente ou duração inválida: ${media.file}`);
    continue;
  }
  const fps = 16 / duration;
  const filter = `fps=${fps},scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,tile=4x4`;
  const result = spawnSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-i', input, '-vf', filter, '-frames:v', '1', output], { encoding: 'utf8' });
  if (result.status !== 0) failures.push(`${media.file}: ${result.stderr?.trim() || result.error?.message || `exit ${result.status}`}`);
  else console.log(`Contact sheet: ${output}`);
}
if (failures.length) {
  console.error(failures.join('\n'));
  process.exit(1);
}
