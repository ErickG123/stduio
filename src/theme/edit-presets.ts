export type EditPresetName = 'unboxing' | 'review' | 'news' | 'shorts-derived' | 'vertical-original';

export const EDIT_PRESETS: Record<EditPresetName, {
  visual: 'clean' | 'dynamic';
  captions: 'long' | 'unboxing' | 'review' | 'news' | 'shorts';
  intro: 'main' | 'bumper' | 'none';
  endScreen: boolean;
  transitions: 'minimal' | 'editorial';
  fullVideoCta: boolean;
}> = {
  unboxing: { visual: 'clean', captions: 'unboxing', intro: 'main', endScreen: true, transitions: 'minimal', fullVideoCta: false },
  review: { visual: 'clean', captions: 'review', intro: 'main', endScreen: true, transitions: 'minimal', fullVideoCta: false },
  news: { visual: 'dynamic', captions: 'news', intro: 'none', endScreen: true, transitions: 'editorial', fullVideoCta: false },
  'shorts-derived': { visual: 'dynamic', captions: 'shorts', intro: 'bumper', endScreen: false, transitions: 'minimal', fullVideoCta: true },
  'vertical-original': { visual: 'clean', captions: 'shorts', intro: 'none', endScreen: false, transitions: 'minimal', fullVideoCta: false },
};
