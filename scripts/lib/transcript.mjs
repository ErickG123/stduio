import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, extname } from 'node:path';
import { parseCaptionFile, exportCaptionFiles, applyExactGlossary } from '../../src/features/captions/utils/caption-utils.mjs';
import glossary from '../../src/features/captions/config/glossary.json' with { type: 'json' };

function parseTimestamp(value) {
  if (typeof value === 'number') return value * 1000;
  const match = String(value ?? '').match(/(?:(\d+):)?(\d{2}):(\d{2})[,.](\d{1,3})/);
  if (!match) return null;
  return (((Number(match[1] ?? 0) * 60 + Number(match[2])) * 60 + Number(match[3])) * 1000) + Number(match[4].padEnd(3, '0'));
}

export function whisperJsonToSegments(raw) {
  const list = raw.transcription ?? raw.segments ?? raw.results ?? [];
  return list.map((segment) => {
    const from = segment.timestamps?.from ?? segment.start ?? segment.offsets?.from;
    const to = segment.timestamps?.to ?? segment.end ?? segment.offsets?.to;
    const startMs = parseTimestamp(from);
    const endMs = parseTimestamp(to);
    const tokens = (segment.tokens ?? []).filter((token) => !token.special && token.text?.trim());
    const words = tokens.map((token) => ({
      text: token.text,
      startMs: parseTimestamp(token.timestamps?.from ?? token.start ?? token.offsets?.from),
      endMs: parseTimestamp(token.timestamps?.to ?? token.end ?? token.offsets?.to),
      confidence: Number.isFinite(token.p) ? token.p : Number.isFinite(token.probability) ? token.probability : null,
    })).filter((word) => Number.isFinite(word.startMs) && Number.isFinite(word.endMs) && word.endMs > word.startMs);
    const confidenceValues = tokens.map((token) => token.p ?? token.probability).filter(Number.isFinite);
    return {
      text: String(segment.text ?? tokens.map((token) => token.text).join('')).trim(),
      startMs,
      endMs,
      confidence: confidenceValues.length ? confidenceValues.reduce((a, b) => a + b, 0) / confidenceValues.length : null,
      ...(words.length ? { words } : {}),
    };
  }).filter((segment) => segment.text && Number.isFinite(segment.startMs) && Number.isFinite(segment.endMs) && segment.endMs > segment.startMs);
}

export function reviewedTranscriptSegments(segments, customGlossary = glossary) {
  return segments.map((segment) => {
    const text = applyExactGlossary(segment.text, customGlossary);
    const confidence = segment.confidence;
    return {
      ...segment,
      text,
      ...(segment.words ? { words: segment.words.map((word) => ({ ...word, text: applyExactGlossary(word.text, customGlossary) })) } : {}),
      reviewRequired: confidence !== null && confidence < 0.62,
    };
  });
}

export function importCaptionFile(inputPath, format) {
  const captions = parseCaptionFile(readFileSync(inputPath, 'utf8'), format);
  const segments = captions.map((caption) => ({ text: applyExactGlossary(caption.text, glossary), startMs: caption.startMs, endMs: caption.endMs, confidence: null }));
  return { schemaVersion: 1, language: 'pt-BR', provider: 'imported', sourceFile: inputPath, segments, reviewRequired: [] };
}

export function wordCaptionsFromSegments(segments) {
  const wordTimed = segments.some((segment) => Array.isArray(segment.words) && segment.words.length > 0);
  if (wordTimed) return { wordTimingsAvailable: true, cues: segments.flatMap((segment) => segment.words ?? []).map((word) => ({ text: word.text, startMs: word.startMs, endMs: word.endMs, timestampMs: word.startMs, confidence: word.confidence })) };
  return { wordTimingsAvailable: false, cues: segments.map((segment) => ({ text: segment.text, startMs: segment.startMs, endMs: segment.endMs, timestampMs: null, confidence: segment.confidence })) };
}

export function saveCaptionSet(captionDir, segments) {
  mkdirSync(captionDir, { recursive: true });
  const captionData = wordCaptionsFromSegments(segments);
  const captions = exportCaptionFiles(captionData.cues);
  writeFileSync(`${captionDir}/captions.json`, `${JSON.stringify(captionData, null, 2)}\n`, 'utf8');
  writeFileSync(`${captionDir}/captions.srt`, captions.srt, 'utf8');
  writeFileSync(`${captionDir}/captions.vtt`, captions.vtt, 'utf8');
  return captionData;
}

export function readRawTranscript(path) {
  return JSON.parse(readFileSync(path, 'utf8'));
}

export function inferCaptionFormat(path) {
  const extension = extname(path).toLowerCase();
  if (extension === '.srt') return 'srt';
  if (extension === '.vtt') return 'vtt';
  if (extension === '.json') return 'json';
  throw new Error(`Caption file must be .srt, .vtt, or .json: ${path}`);
}

export function saveJson(path, data) {
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, `${JSON.stringify(data, null, 2)}\n`, 'utf8');
}
