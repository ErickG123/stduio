export const BRAND = {
  black: '#07080A',
  graphite: '#181B21',
  paper: '#F7F6F7',
  red: '#FF293E',
  redDark: '#B90822',
  magenta: '#FF3DCF',
  yellow: '#FFE62D',
  secondary: '#AEB0B9',
} as const;

export const FONT = {
  display: 'Impact, "Arial Narrow", "Arial Black", Arial, sans-serif',
  body: 'Arial, Helvetica, sans-serif',
} as const;

export const SPACE = {
  xs: 8,
  sm: 16,
  md: 24,
  lg: 40,
  xl: 64,
  safe16x9: 96,
  safe9x16: 72,
} as const;

export type BrandVariant = 'colecao' | 'news' | 'shorts';

export const VARIANTS: Record<BrandVariant, {
  accent: string;
  background: string;
  effects: 'subtle' | 'bold';
  label: string;
}> = {
  colecao: { accent: BRAND.red, background: BRAND.black, effects: 'subtle', label: 'COLEÇÃO' },
  news: { accent: BRAND.magenta, background: BRAND.black, effects: 'bold', label: 'NOTÍCIAS' },
  shorts: { accent: BRAND.yellow, background: BRAND.black, effects: 'bold', label: 'SHORTS' },
};

export const FPS = 30;
