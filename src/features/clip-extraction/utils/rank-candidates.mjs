const POSITIVE = [
  ['surprise', /surpreend|inesperad|não esperava|olha isso|repara nisso/i, 1.2],
  ['opinion', /eu acho|na minha opinião|eu gostei|eu não gostei|pra mim|para mim/i, 1.1],
  ['comparison', /diferente|compar|melhor|pior|enquanto|já no volume/i, 0.8],
  ['collection', /coleção.{0,55}(completa|volume|atualizada)|do volume \d+ ao|todos os volumes|primeiro.*último/i, 1.3],
  ['physical-detail', /capa|lombada|acabamento|edição japonesa|papel|impressão|volumes ficam juntos/i, 0.9],
];
const CTA_ONLY = /inscreva-se|se inscreve|segue lá|link na bio|curte e compartilha/i;
const CONTEXT_DEPENDENT = /isso|esse|essa|aquilo|como eu disse|por causa disso|daquele jeito/i;

export function rankCandidates(segments, { minSeconds = 12, maxSeconds = 45, targetSeconds = 28, limit = 6 } = {}) {
  const ordered = segments
    .filter((segment) => Number.isFinite(segment.startMs) && Number.isFinite(segment.endMs) && segment.endMs > segment.startMs && segment.text?.trim())
    .sort((a, b) => a.startMs - b.startMs);
  const candidates = [];

  for (let start = 0; start < ordered.length; start++) {
    for (let end = start; end < ordered.length; end++) {
      const clipStart = ordered[start].startMs;
      const clipEnd = ordered[end].endMs;
      const duration = (clipEnd - clipStart) / 1000;
      if (duration > maxSeconds) break;
      if (duration < minSeconds) continue;
      const selected = ordered.slice(start, end + 1);
      const text = selected.map((segment) => segment.text.trim()).join(' ').replace(/\s+/g, ' ');
      const words = text.split(/\s+/).filter(Boolean).length;
      const tags = [];
      let score = Math.max(0, 1 - Math.abs(duration - targetSeconds) / maxSeconds) * 0.4;
      for (const [tag, pattern, weight] of POSITIVE) if (pattern.test(text)) { score += weight; tags.push(tag); }
      const signalDensity = selected.reduce((count, segment) => count + POSITIVE.filter(([, pattern]) => pattern.test(segment.text)).length, 0) / selected.length;
      score += signalDensity * 1.1;
      score -= selected.filter((segment) => CTA_ONLY.test(segment.text) && !POSITIVE.some(([, pattern]) => pattern.test(segment.text))).length * 1.3;
      if (words < 24) score -= 0.8;
      if (/^(e|mas|então|porque|por isso)\b/i.test(text)) score -= 0.35;
      if (!/[.!?…]$/.test(text)) score -= 0.15;
      score = Math.max(0, Math.min(1, score / 4.5));
      if (score < 0.22) continue;
      candidates.push({
        startMs: clipStart,
        endMs: clipEnd,
        durationMs: clipEnd - clipStart,
        text,
        score: Number(score.toFixed(3)),
        reason: tags.length ? `Sinais textuais: ${tags.join(', ')}; revisar o trecho audiovisual.` : 'Janela coerente pelo tamanho e fechamento de fala; requer revisão audiovisual.',
        signals: tags,
        contextDependencies: CONTEXT_DEPENDENT.test(text) ? ['Revisar referência de pronomes/deixis no início do corte.'] : [],
        transcriptConfidence: selected.every((segment) => segment.confidence == null) ? null : Number((selected.reduce((sum, segment) => sum + (segment.confidence ?? 0), 0) / selected.length).toFixed(3)),
      });
    }
  }

  candidates.sort((a, b) => b.score - a.score || a.startMs - b.startMs);
  const picked = [];
  for (const candidate of candidates) {
    const overlaps = picked.some((item) => Math.max(0, Math.min(item.endMs, candidate.endMs) - Math.max(item.startMs, candidate.startMs)) / Math.min(item.durationMs, candidate.durationMs) > 0.55);
    if (!overlaps) picked.push(candidate);
    if (picked.length === limit) break;
  }
  return picked;
}
