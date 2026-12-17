import type { ClipManifest, NativeVerticalManifest } from '../types/clip-manifest';

const baseCaption = { startMs: 0, endMs: 2400, timestampMs: 0, confidence: 1, text: 'Demonstração visual — inserir fala revisada.' };

export const derivedShortDemo: ClipManifest = {
  schemaVersion: 1,
  id: 'demo-derived-short',
  title: 'Short derivado — DEMONSTRAÇÃO',
  origin: 'derived',
  source: { projectId: 'demo', path: '', parentVideoId: 'demo-parent-16x9', sourceInMs: 0, sourceOutMs: 15000, durationMs: 15000, durationSeconds: 15, fps: 30, width: 1920, height: 1080, aspectRatio: 16 / 9 },
  editorial: { hook: 'MANGÁ ATLAS — TESTE DE COMPOSIÇÃO', transcriptText: '', rationale: 'Fixture sintética, não representa corte editorial real.', confidence: 0, contextDependencies: [], status: 'proposed', reviewedBy: null, reviewedAt: null },
  crop: { mode: 'editorial-card', decisionReason: 'Sem mídia real; preview vetorial do template.', keyframes: [{ frame: 0, x: 50, y: 50, source: 'auto-center', confidence: null }], subjectBox: null },
  captions: { cues: [baseCaption], wordTimingsAvailable: false, preset: 'shorts' },
  platform: { 'youtube-shorts': { title: 'Short de demonstração Mangá Atlas', description: 'Preview sintético do template.', hashtags: ['MangaAtlas'], cta: '', parentVideoUrl: null } },
  approval: 'proposed',
};

export const nativeVerticalDemo: NativeVerticalManifest = {
  schemaVersion: 1,
  id: 'demo-native-vertical',
  origin: 'native',
  sourcePath: '',
  durationMs: 15000,
  fps: 30,
  width: 1080,
  height: 1920,
  preset: 'short-unboxing',
  hook: 'UNBOXING VERTICAL — DEMONSTRAÇÃO',
  captions: [baseCaption],
  captionPreset: 'unboxing',
  wordTimingsAvailable: false,
  safeAreaPlatform: 'youtube-shorts',
  fullVideoCta: null,
};
