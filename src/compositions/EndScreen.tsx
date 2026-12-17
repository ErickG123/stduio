import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { BRAND, FONT } from '../theme/tokens';
import { MangaBackdrop } from '../components/MangaBackdrop';
import { CircleLogo } from '../components/CircleLogo';
import { AudioIdentity } from '../components/AudioIdentity';

const RecommendationSlot: React.FC<{ index: number }> = ({ index }) => (
  <div style={{ display: 'flex', flexDirection: 'column', gap: 12, alignItems: 'flex-start' }}>
    <div style={{ color: BRAND.yellow, fontSize: 19, fontFamily: FONT.body, fontWeight: 900, letterSpacing: 1 }}>VÍDEO RECOMENDADO {index}</div>
    <div aria-label={`Área reservada para elemento real do YouTube Studio ${index}`} style={{ width: 470, aspectRatio: '16 / 9', border: `2px solid ${BRAND.red}`, background: 'rgba(0,0,0,.34)' }}/>
  </div>
);

export const EndScreen: React.FC<{ vertical?: boolean; artDirection?: 'clean' | 'dynamic' }> = ({ vertical = false, artDirection = 'clean' }) => {
  const frame = useCurrentFrame();
  const fade = interpolate(frame, [0, 22], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill>
    <MangaBackdrop variant={artDirection === 'dynamic' ? 'news' : 'colecao'} energetic={artDirection === 'dynamic'}/>
    <AbsoluteFill style={{ padding: vertical ? '104px 76px' : '96px 112px', opacity: fade, boxSizing: 'border-box' }}>
      {vertical ? <div style={{ display: 'flex', alignItems: 'center', flexDirection: 'column', textAlign: 'center', gap: 30, paddingTop: 55 }}>
        <CircleLogo size={260}/>
        <div style={{ color: BRAND.paper, fontFamily: FONT.display, fontSize: 76, fontWeight: 900, lineHeight: 1 }}>CURTIU O VÍDEO?</div>
        <div style={{ color: BRAND.paper, fontFamily: FONT.body, fontSize: 32, fontWeight: 900 }}>INSCREVA-SE NO CANAL</div>
        <div style={{ color: BRAND.yellow, fontFamily: FONT.body, fontSize: 32, fontWeight: 800 }}>INSTAGRAM: @mangaatlas</div>
        <div style={{ width: 500, height: 4, background: BRAND.red, marginTop: 20 }}/>
      </div> : <>
        <div style={{ color: BRAND.paper, fontFamily: FONT.display, fontSize: 82, fontWeight: 900 }}>CURTIU O VÍDEO?</div>
        <div style={{ color: BRAND.secondary, fontFamily: FONT.body, fontSize: 30, marginTop: 10 }}>A próxima leitura começa por aqui.</div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 54, flex: 1, marginTop: 56 }}>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22, minWidth: 560 }}>
            <CircleLogo size={218}/>
            <div style={{ color: BRAND.paper, fontFamily: FONT.body, fontSize: 29, fontWeight: 900 }}>INSCREVA-SE NO CANAL</div>
            <div style={{ color: BRAND.yellow, fontFamily: FONT.body, fontSize: 28, fontWeight: 800 }}>INSTAGRAM: @mangaatlas</div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 22, alignItems: 'flex-start' }}>
            <div style={{ color: BRAND.paper, fontFamily: FONT.body, fontSize: 26, fontWeight: 900 }}>CONTINUE ASSISTINDO</div>
            <div style={{ display: 'flex', gap: 22 }}><RecommendationSlot index={1}/><RecommendationSlot index={2}/></div>
          </div>
        </div>
      </>}
    </AbsoluteFill>
    <AudioIdentity cue="outro" gain={0.45}/>
  </AbsoluteFill>;
};
