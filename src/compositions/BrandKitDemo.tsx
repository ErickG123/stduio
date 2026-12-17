import React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import { MangaTitleCard } from '../components/MangaTitleCard';
import { MangaChapterTransition } from '../components/MangaChapterTransition';
import { MangaCollectionShowcase } from '../components/MangaCollectionShowcase';
import { MangaEditorialCard } from '../components/MangaEditorialCard';
import { MangaAtlasCaptions } from '../features/captions/components/MangaAtlasCaptions';
import { BRAND, FONT } from '../theme/tokens';

export const MangaTitleCardDemo: React.FC = () => <AbsoluteFill style={{ background: BRAND.black, justifyContent: 'center', padding: 120 }}><MangaTitleCard title="OBRA • DADO DE DEMONSTRAÇÃO" author="Autor (exemplo)" publisher="Editora (exemplo)" volume="Volume (exemplo)" variant="clean"/></AbsoluteFill>;
export const MangaEditorialCardDemo: React.FC = () => <AbsoluteFill style={{ background: BRAND.black, justifyContent: 'center', alignItems: 'center' }}><MangaEditorialCard kicker="CARD EDITORIAL • DEMO" title="INFORMAÇÃO VERIFICADA" body="Substituir por texto aprovado e fonte documentada." source="Fonte revisada no briefing"/></AbsoluteFill>;
export const MangaCollectionShowcaseDemo: React.FC = () => <MangaCollectionShowcase title="COLEÇÃO • PLACEHOLDER" subtitle="Trocar por gravação própria dos volumes"/>;
export const MangaChapterTransitionDemo: React.FC = () => <AbsoluteFill style={{ background: BRAND.black }}><Sequence durationInFrames={45}><MangaChapterTransition title="SEÇÃO DE DEMONSTRAÇÃO"/></Sequence></AbsoluteFill>;

const demoCues = [
  { text: 'LEGENDA DE DEMONSTRAÇÃO', startMs: 0, endMs: 1500, timestampMs: null, confidence: 1 },
  { text: 'Revisar fala e timing reais', startMs: 1500, endMs: 3200, timestampMs: null, confidence: 1 },
];
export const MangaCaptionDemo9x16: React.FC = () => <AbsoluteFill style={{ background: 'linear-gradient(140deg,#07080A,#181B21)', justifyContent: 'center', alignItems: 'center' }}>
  <div style={{ color: BRAND.yellow, fontFamily: FONT.body, fontSize: 24, position: 'absolute', top: 150, left: 60 }}>CAPTIONS • FIXTURE SINTÉTICA</div>
  <div style={{ color: BRAND.paper, fontFamily: FONT.display, fontSize: 74, textAlign: 'center', padding: 80 }}>YURU CAMP<br/>COLEÇÃO DE TESTE</div>
  <MangaAtlasCaptions captions={demoCues} preset="shorts" platform="youtube-shorts" mode="block" showSafeArea/>
</AbsoluteFill>;
