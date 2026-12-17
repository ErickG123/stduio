import manifest from '../../projects/MA-YT-001-importados/manifest.json';

export type Segment = {
  id: string;
  kind?: 'footage' | 'bumper' | 'brand-intro';
  label: string;
  summary: string;
  durationFrames: number;
  sourceInSeconds: number | null;
  sourceOutSeconds: number | null;
  /** Caminho dentro de public/footage; null mantém o cartão de storyboard. */
  video: string | null;
  lowerThird: { title?: string; work?: string; volume?: string; publisher?: string } | null;
};

/** Os dados de cena são lidos do manifesto do projeto, fonte única do storyboard. */
export const project001 = manifest.scenes as Segment[];
