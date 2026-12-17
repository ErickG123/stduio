import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { extname, resolve } from 'node:path';
import { inferCaptionFormat, importCaptionFile, saveCaptionSet, saveJson } from '../lib/transcript.mjs';
import { validateCaptions } from '../../src/features/captions/utils/caption-utils.mjs';

const args = process.argv.slice(2);
const value = (name) => { const index = args.indexOf(`--${name}`); return index < 0 ? null : args[index + 1]; };
const projectId = value('project');
const input = value('input');
if (!projectId || !input || !/^[a-z0-9][a-z0-9_-]{1,63}$/i.test(projectId)) {
  console.error('Usage: npm run captions:import -- --project <id> --input <captions.srt|captions.vtt>'); process.exit(2);
}
const source = resolve(input);
if (!existsSync(source)) throw new Error(`Caption input does not exist: ${source}`);
const format = inferCaptionFormat(source);
if (format === 'json') throw new Error('Input must be SRT or VTT; JSON transcripts are created by the transcription provider.');
const directory = resolve('projects', projectId, 'captions');
mkdirSync(directory, { recursive: true });
const transcript = importCaptionFile(source, format);
const cues = transcript.segments.map((segment) => ({ text: segment.text, startMs: segment.startMs, endMs: segment.endMs, timestampMs: null, confidence: null }));
const durationSeconds = Number(value('duration') || 0);
const errors = durationSeconds ? validateCaptions(cues, durationSeconds * 1000) : [];
saveJson(resolve(directory, 'transcript.raw.json'), transcript);
saveJson(resolve(directory, 'transcript.reviewed.json'), transcript);
saveCaptionSet(directory, transcript.segments);
writeFileSync(resolve(directory, 'caption-review-report.md'), `# Revisão de captions — ${projectId}\n\n- Fonte importada: ${source}\n- Formato: ${extname(source).slice(1).toUpperCase()}\n- Timestamps por palavra: não fornecidos; captions preservadas por bloco.\n- Validação: ${errors.length ? 'falhou' : durationSeconds ? 'passou' : 'duração da mídia não informada; falta validação do limite final'}\n${errors.map((error) => `- ERRO: ${error}`).join('\n')}\n- Revisão humana de conteúdo e sincronização: pendente.\n`, 'utf8');
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
console.log(`Imported ${cues.length} caption cues to ${directory}; word-level timing was not inferred.`);
