import type { Caption, CaptionPlatform } from '../../captions/types/captions';

export type ClipOrigin = 'derived' | 'native';
export type CropMode = 'crop-dynamic' | 'crop-fixed' | 'blurred-background' | 'editorial-card';
export type ClipApproval = 'proposed' | 'approved' | 'rejected';

export type FocusKeyframe = { frame: number; x: number; y: number; source: 'auto-center' | 'manual'; confidence: number | null };
export type NormalizedRect = { x: number; y: number; width: number; height: number };

export type ClipManifest = {
  schemaVersion: 1;
  id: string;
  title: string;
  origin: ClipOrigin;
  source: {
    projectId: string;
    path: string;
    parentVideoId: string | null;
    sourceInMs: number;
    sourceOutMs: number;
    durationMs: number;
    durationSeconds: number;
    fps: number;
    width: number;
    height: number;
    aspectRatio: number;
  };
  editorial: {
    hook: string;
    transcriptText: string;
    rationale: string;
    confidence: number;
    contextDependencies: string[];
    status: ClipApproval;
    reviewedBy: string | null;
    reviewedAt: string | null;
  };
  crop: {
    mode: CropMode;
    decisionReason: string;
    keyframes: FocusKeyframe[];
    subjectBox: NormalizedRect | null;
    contentRect?: [number, number, number, number];
  };
  captions: { cues: Caption[]; wordTimingsAvailable: boolean; preset: 'long' | 'unboxing' | 'review' | 'news' | 'shorts'; mode?: 'block' | 'word' };
  platform: Partial<Record<CaptionPlatform, { title: string; description: string; hashtags: string[]; cta: string; parentVideoUrl: string | null }>>;
  approval: ClipApproval;
  presentation?: {
    style?: 'collection';
    openingTitleSeconds?: number;
    workTitle?: string;
    persistentHeader?: boolean;
    postRollSeconds?: number;
    fullVideoCtaAuthorized?: boolean;
    fullVideoCtaLabel?: string;
    ctaQuestion?: string;
    ctaHandle?: string;
    coverSupport?: { path: string; startSeconds: number };
  };
};

export type VerticalPreset = 'news' | 'recommendation' | 'short-unboxing' | 'novelties' | 'narrated-reel';

export type NativeVerticalManifest = {
  schemaVersion: 1;
  id: string;
  origin: 'native';
  sourcePath: string;
  durationMs: number;
  fps: number;
  width: number;
  height: number;
  preset: VerticalPreset;
  hook: string;
  captions: Caption[];
  captionPreset: 'news' | 'unboxing' | 'review' | 'shorts';
  wordTimingsAvailable: boolean;
  safeAreaPlatform: CaptionPlatform;
  fullVideoCta: null;
  approval?: ClipApproval;
};
