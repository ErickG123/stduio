import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

const args = process.argv.slice(2);
const index = args.indexOf('--project');
const id = index >= 0 ? args[index + 1] : undefined;
if (!id || !/^[a-z0-9][a-z0-9-]{1,63}$/i.test(id)) {
  console.error('Uso: npm run footage:inspect-audio -- --project MA-YT-001-importados');
  process.exit(2);
}
const inputDir = resolve('public/footage', id);
const reportPath = join(inputDir, 'ingest-report.json');
if (!existsSync(reportPath)) throw new Error(`Relatório de importação não encontrado: ${reportPath}`);
const { files = [] } = JSON.parse(readFileSync(reportPath, 'utf8'));
const outputDir = resolve('out/qa', id);
mkdirSync(outputDir, { recursive: true });
const results = [];

for (const media of files) {
  if (!media.audio?.length) {
    results.push({ file: media.file, status: 'no-audio-stream' });
    continue;
  }
  const input = join(inputDir, media.file);
  const result = spawnSync('ffmpeg', ['-hide_banner', '-i', input, '-vn', '-af', 'volumedetect', '-f', 'null', '-'], { encoding: 'utf8' });
  const log = `${result.stdout}\n${result.stderr}`;
  const mean = log.match(/mean_volume:\s*(-?[\d.]+)\s*dB/);
  const max = log.match(/max_volume:\s*(-?[\d.]+)\s*dB/);
  if (result.status !== 0 || !mean || !max) throw new Error(`Áudio não analisado em ${media.file}: ${result.stderr?.trim() || result.error?.message || `exit ${result.status}`}`);
  results.push({ file: media.file, status: 'measured', meanVolumeDb: Number(mean[1]), maxVolumeDb: Number(max[1]), note: 'Medição objetiva; escuta humana ainda necessária.' });
  console.log(`Áudio analisado: ${media.file} (média ${mean[1]} dB, pico ${max[1]} dB)`);
}

const target = join(outputDir, 'audio-levels.json');
writeFileSync(target, `${JSON.stringify({ projectId: id, files: results }, null, 2)}\n`, 'utf8');
console.log(`Relatório de áudio: ${target}`);
