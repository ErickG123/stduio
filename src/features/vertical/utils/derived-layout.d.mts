import type { ClipManifest } from '../types/clip-manifest';
export function derivedFrameDurations(manifest: ClipManifest, fps: number): { mainFrames: number; postRollFrames: number; durationInFrames: number };
export function contentRectGeometry(rect: [number, number, number, number], sourceWidth: number, sourceHeight: number, targetWidth: number): { height: number; videoWidth: number; videoHeight: number; left: number; top: number };
