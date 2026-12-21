export function derivedFrameDurations(manifest, fps) {
  const duration = manifest.source.durationMs;
  const postRoll = manifest.presentation?.style === 'collection' ? (manifest.presentation.postRollSeconds ?? 4) : 0;
  if (!Number.isFinite(duration) || duration <= 0 || !Number.isFinite(fps) || fps <= 0 || !Number.isFinite(postRoll) || postRoll < 0) {
    throw new Error('Invalid derived short duration');
  }
  // Decimal milliseconds imported from frame boundaries can differ by a few
  // nanoseconds. Avoid creating an extra frozen frame from that round-off.
  const mainFrames = Math.max(1, Math.ceil(duration * fps / 1000 - 1e-7));
  const postRollFrames = Math.round(postRoll * fps);
  return { mainFrames, postRollFrames, durationInFrames: mainFrames + postRollFrames };
}

export function contentRectGeometry(rect, sourceWidth, sourceHeight, targetWidth) {
  const [x, y, width, height] = rect;
  if (![x, y, width, height, sourceWidth, sourceHeight, targetWidth].every(Number.isFinite) || x < 0 || y < 0 || width <= 0 || height <= 0 || sourceWidth <= 0 || sourceHeight <= 0 || targetWidth <= 0 || x + width > sourceWidth || y + height > sourceHeight) {
    throw new Error('Content rectangle must stay inside the source frame');
  }
  const scale = targetWidth / width;
  return { height: height * scale, videoWidth: sourceWidth * scale, videoHeight: sourceHeight * scale, left: -x * scale, top: -y * scale };
}
