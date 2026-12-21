import type { CaptionPresetName, CaptionPlatform } from '../types/captions';

export type CaptionPreset = {
  fontSize: number;
  maxCharsPerLine: number;
  maxLines: 2;
  bottomOffsetRatio: number;
  wordCombineMs: number;
  animation: 'none' | 'fade' | 'word-highlight';
  highlight: 'none' | 'red' | 'yellow';
};

export const COLLECTION_CAPTION_STYLE = {
  fontSize: 44,
  fadeMs: 120,
  background: 'rgba(0,0,0,.74)',
  padding: '18px 28px',
  borderRadius: 16,
} as const;

export const CAPTION_PRESETS: Record<CaptionPresetName, CaptionPreset> = {
  long: { fontSize: 40, maxCharsPerLine: 42, maxLines: 2, bottomOffsetRatio: 0.085, wordCombineMs: 1700, animation: 'none', highlight: 'none' },
  unboxing: { fontSize: 39, maxCharsPerLine: 40, maxLines: 2, bottomOffsetRatio: 0.16, wordCombineMs: 1900, animation: 'fade', highlight: 'red' },
  review: { fontSize: 42, maxCharsPerLine: 40, maxLines: 2, bottomOffsetRatio: 0.13, wordCombineMs: 1500, animation: 'fade', highlight: 'red' },
  news: { fontSize: 48, maxCharsPerLine: 34, maxLines: 2, bottomOffsetRatio: 0.2, wordCombineMs: 1050, animation: 'word-highlight', highlight: 'yellow' },
  shorts: { fontSize: 50, maxCharsPerLine: 32, maxLines: 2, bottomOffsetRatio: 0.22, wordCombineMs: 1150, animation: 'word-highlight', highlight: 'red' },
};

// Conservative configurable starting margins; platform UI changes over time.
export const CAPTION_SAFE_AREAS: Record<CaptionPlatform, { top: number; right: number; bottom: number; left: number }> = {
  youtube: { top: 70, right: 80, bottom: 70, left: 80 },
  'youtube-shorts': { top: 150, right: 150, bottom: 310, left: 80 },
  'instagram-reels': { top: 170, right: 145, bottom: 330, left: 90 },
  tiktok: { top: 160, right: 150, bottom: 360, left: 80 },
};
