import { parseSrt, parseVtt, serializeSrt, serializeVtt } from '@remotion/captions';

export function parseCaptionFile(content, format) {
  if (format === 'srt') return parseSrt({ input: content, strict: false }).captions;
  if (format === 'vtt') return parseVtt({ input: content }).captions;
  throw new Error(`Unsupported caption format: ${format}`);
}

export function validateCaptions(captions, durationMs, { maxCharsPerLine = 42, maxLines = 2 } = {}) {
  const errors = [];
  let previousStart = -1;
  captions.forEach((caption, index) => {
    if (!Number.isFinite(caption.startMs) || !Number.isFinite(caption.endMs)) errors.push(`caption ${index}: timestamps must be finite`);
    if (caption.startMs < 0 || caption.endMs <= caption.startMs) errors.push(`caption ${index}: invalid time range`);
    if (caption.startMs < previousStart) errors.push(`caption ${index}: not in chronological order`);
    if (caption.endMs > durationMs) errors.push(`caption ${index}: extends beyond media duration`);
    const lines = String(caption.text).split(/\r?\n/);
    if (lines.length > maxLines) errors.push(`caption ${index}: exceeds ${maxLines} lines`);
    if (lines.some((line) => line.length > maxCharsPerLine)) errors.push(`caption ${index}: line exceeds ${maxCharsPerLine} characters`);
    if (!String(caption.text).trim()) errors.push(`caption ${index}: empty text`);
    previousStart = caption.startMs;
  });
  return errors;
}

export function sliceCaptionsForClip(captions, sourceInMs, sourceOutMs) {
  if (!(sourceInMs >= 0 && sourceOutMs > sourceInMs)) throw new Error('Invalid source clip range');
  return captions
    .filter((caption) => caption.startMs >= sourceInMs && caption.endMs <= sourceOutMs)
    .map((caption) => ({ ...caption, startMs: caption.startMs - sourceInMs, endMs: caption.endMs - sourceInMs }));
}

export function applyExactGlossary(text, glossary) {
  let result = text;
  for (const entry of glossary) {
    for (const alias of entry.aliases ?? []) {
      if (alias.toLocaleLowerCase('pt-BR') === entry.canonical.toLocaleLowerCase('pt-BR')) continue;
      const escaped = alias.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      result = result.replace(new RegExp(`(^|[^\\p{L}\\p{N}])(${escaped})(?=$|[^\\p{L}\\p{N}])`, 'giu'), (_match, prefix) => `${prefix}${entry.canonical}`);
    }
  }
  return result;
}

export function exportCaptionFiles(captions) {
  const lines = captions.map((caption) => [caption]);
  return { srt: serializeSrt({ lines }), vtt: serializeVtt({ lines }) };
}
