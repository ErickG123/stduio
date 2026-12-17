import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, extname, join, resolve } from 'node:path';

const args = process.argv.slice(2);
const projectIndex = args.indexOf('--project');
const separatorIndex = args.indexOf('--');
const projectId = projectIndex >= 0 ? args[projectIndex + 1] : undefined;
const sources = separatorIndex >= 0 ? args.slice(separatorIndex + 1) : [];
if (!projectId || !/^[a-z0-9][a-z0-9-]{1,63}$/i.test(projectId) || sources.length === 0) {
  console.error('Uso: npm run footage:import -- --project MA-YT-001 -- <arquivo.mp4> [outro.mov]');
  process.exit(2);
}

const root = process.cwd();
const targetDir = resolve(root, 'public', 'footage', projectId);
mkdirSync(targetDir, { recursive: true });
const reportPath = join(targetDir, 'ingest-report.json');
const existing = existsSync(reportPath) ? JSON.parse(readFileSync(reportPath, 'utf8')) : { projectId, importedAt: new Date().toISOString(), files: [] };
const errors = [];

for (const sourceArg of sources) {
  const source = resolve(root, sourceArg);
  if (!existsSync(source)) {
    errors.push(`Arquivo não encontrado: ${sourceArg}`);
    continue;
  }
  const extension = extname(source).toLowerCase();
  if (!['.mp4', '.mov', '.m4v', '.mkv', '.webm'].includes(extension)) {
    errors.push(`Formato não suportado: ${sourceArg}`);
    continue;
  }
  let targetName = basename(source);
  let target = join(targetDir, targetName);
  let suffix = 1;
  while (existsSync(target)) {
    targetName = `${basename(source, extension)}-${suffix++}${extension}`;
    target = join(targetDir, targetName);
  }

  const probe = spawnSync('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', source], { encoding: 'utf8' });
  if (probe.status !== 0) {
    errors.push(`ffprobe falhou em ${sourceArg}: ${probe.stderr?.trim() || probe.error?.message || `exit ${probe.status}`}`);
    continue;
  }
  const data = JSON.parse(probe.stdout);
  const video = data.streams?.find((stream) => stream.codec_type === 'video');
  const audio = data.streams?.filter((stream) => stream.codec_type === 'audio') ?? [];
  if (!video) {
    errors.push(`Nenhuma faixa de vídeo encontrada: ${sourceArg}`);
    continue;
  }

  copyFileSync(source, target, 1); // COPYFILE_EXCL: never replace existing media.
  existing.files.push({
    file: targetName,
    relativePath: `footage/${projectId}/${targetName}`,
    bytes: data.format?.size ? Number(data.format.size) : undefined,
    durationSeconds: data.format?.duration ? Number(data.format.duration) : undefined,
    container: data.format?.format_name,
    video: {
      codec: video.codec_name,
      width: video.width,
      height: video.height,
      rotation: Number(video.tags?.rotate ?? video.side_data_list?.find((entry) => entry.rotation !== undefined)?.rotation ?? 0),
      frameRate: video.avg_frame_rate,
      pixelFormat: video.pix_fmt,
    },
    audio: audio.map((stream) => ({ codec: stream.codec_name, channels: stream.channels, sampleRate: stream.sample_rate, language: stream.tags?.language })),
  });
  console.log(`Copiado sem alterar o original: ${sourceArg} → public/footage/${projectId}/${targetName}`);
}

writeFileSync(reportPath, `${JSON.stringify(existing, null, 2)}\n`, 'utf8');
if (errors.length) {
  console.error(errors.join('\n'));
  process.exitCode = 1;
} else {
  console.log(`Metadados ffprobe registrados em public/footage/${projectId}/ingest-report.json`);
}
