import React from 'react';
import { Audio, staticFile, useVideoConfig } from 'remotion';
import { interpolate } from 'remotion';

export type AudioIdentityCue = 'signature' | 'bumper' | 'chapter' | 'outro';
const cueFiles: Record<AudioIdentityCue, string> = {
  signature: 'audio/brand/signature.wav',
  bumper: 'audio/brand/bumper.wav',
  chapter: 'audio/brand/chapter.wav',
  outro: 'audio/brand/outro-bed.wav',
};

export const AudioIdentity: React.FC<{ cue: AudioIdentityCue; gain?: number }> = ({ cue, gain = 1 }) => {
  const { fps } = useVideoConfig();
  const fadeFrames = Math.round(fps * 0.18);
  const fadeOutStart = cue === 'outro' ? 14 * fps : 0.82 * fps;
  return <Audio src={staticFile(cueFiles[cue])} volume={(currentFrame) => {
    const fadeIn = interpolate(currentFrame, [0, fadeFrames], [0, gain], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    const fadeOut = interpolate(currentFrame, [fadeOutStart, fadeOutStart + fadeFrames], [gain, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    return Math.min(fadeIn, fadeOut);
  }} startFrom={0} playbackRate={1} />;
};
