import type { Caption } from '@remotion/captions';

export type { Caption };

export type TranscriptWord = {
  text: string;
  startMs: number;
  endMs: number;
  confidence: number | null;
};

export type TranscriptSegment = {
  text: string;
  startMs: number;
  endMs: number;
  confidence: number | null;
  words?: TranscriptWord[];
};

export type TranscriptDocument = {
  schemaVersion: 1;
  language: 'pt-BR' | string;
  provider: 'whisper.cpp' | 'imported';
  sourceFile: string;
  segments: TranscriptSegment[];
  reviewRequired: Array<{ startMs: number; endMs: number; text: string; reason: string }>;
};

export type CaptionPresetName = 'long' | 'unboxing' | 'review' | 'news' | 'shorts';
export type CaptionPlatform = 'youtube' | 'youtube-shorts' | 'instagram-reels' | 'tiktok';

export type CaptionRenderProps = {
  captions: Caption[];
  preset: CaptionPresetName;
  platform: CaptionPlatform;
  mode: 'block' | 'word';
  showSafeArea?: boolean;
};
