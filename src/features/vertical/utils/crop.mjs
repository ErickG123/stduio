export function chooseSafeCropMode(input) {
  if (input.requested === 'editorial-card') return { mode: 'editorial-card', reason: 'Editor pediu card editorial.' };
  if (input.subjectBox && rectanglesOverlap(input.subjectBox, input.captionBox)) {
    return { mode: 'blurred-background', reason: 'Fallback: a legenda cobre a área protegida do assunto.' };
  }
  if (input.requested === 'crop-dynamic' && !input.hasReviewedFocus) {
    return { mode: input.sourceIsPortrait ? 'crop-fixed' : 'blurred-background', reason: 'Fallback: foco dinâmico ainda não foi revisado.' };
  }
  if (input.requested === 'crop-fixed' && input.sourceIsPortrait) {
    return { mode: 'crop-fixed', reason: 'Enquadramento vertical de origem preservado.' };
  }
  return { mode: input.requested, reason: input.hasReviewedFocus ? 'Enquadramento revisado.' : 'Foco central inicial; requer inspeção visual.' };
}

export function rectanglesOverlap(a, b) {
  return a.x < b.x + b.width && a.x + a.width > b.x && a.y < b.y + b.height && a.y + a.height > b.y;
}

export function focusAtFrame(keyframes, frame) {
  if (keyframes.length === 0) return { x: 50, y: 50 };
  const sorted = [...keyframes].sort((a, b) => a.frame - b.frame);
  if (frame <= sorted[0].frame) return { x: sorted[0].x, y: sorted[0].y };
  const last = sorted[sorted.length - 1];
  if (frame >= last.frame) return { x: last.x, y: last.y };
  const nextIndex = sorted.findIndex((item) => item.frame >= frame);
  const left = sorted[nextIndex - 1];
  const right = sorted[nextIndex];
  const amount = (frame - left.frame) / (right.frame - left.frame);
  return { x: left.x + (right.x - left.x) * amount, y: left.y + (right.y - left.y) * amount };
}
