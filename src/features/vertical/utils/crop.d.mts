import type { CropMode, FocusKeyframe, NormalizedRect } from '../types/clip-manifest';
export type CropDecision = { mode: CropMode; reason: string };
export function chooseSafeCropMode(input: { requested: CropMode; hasReviewedFocus: boolean; subjectBox: NormalizedRect | null; captionBox: NormalizedRect; sourceIsPortrait: boolean }): CropDecision;
export function rectanglesOverlap(a: NormalizedRect, b: NormalizedRect): boolean;
export function focusAtFrame(keyframes: FocusKeyframe[], frame: number): { x: number; y: number };
