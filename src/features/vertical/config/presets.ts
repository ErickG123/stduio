import type { VerticalPreset } from '../types/clip-manifest';

export const VERTICAL_PRESETS: Record<VerticalPreset, { caption: 'news' | 'unboxing' | 'review' | 'shorts'; accent: string; bumper: boolean; ctaFullVideo: boolean }> = {
  news: { caption: 'news', accent: '#FF3DCF', bumper: false, ctaFullVideo: false },
  recommendation: { caption: 'shorts', accent: '#FFE62D', bumper: false, ctaFullVideo: false },
  'short-unboxing': { caption: 'unboxing', accent: '#FF293E', bumper: false, ctaFullVideo: false },
  novelties: { caption: 'news', accent: '#FFE62D', bumper: false, ctaFullVideo: false },
  'narrated-reel': { caption: 'review', accent: '#FF293E', bumper: false, ctaFullVideo: false },
};
