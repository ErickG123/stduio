import React from 'react';
import { AbsoluteFill, Audio, Easing, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { MangaAtlasLogo } from '../components/MangaAtlasLogo';
import { BRAND, FONT } from '../theme/tokens';
import { ShelfWall } from './ChannelIntro';

export const CHANNEL_END_SCREEN_FRAMES = 450;

/**
 * Posições em 1920x1080 onde os elementos do YouTube Studio são encaixados.
 * Os tamanhos (vídeo 615x346, inscrição 296) são medidas de terceiros; o YouTube não publica valores oficiais.
 */
export const END_SCREEN_SLOTS = {
  videos: [
    { x: 270, y: 236, width: 615, height: 346, label: 'ASSISTA TAMBÉM' },
    { x: 1035, y: 236, width: 615, height: 346, label: 'PRÓXIMA LEITURA' },
  ],
  subscribe: { x: 812, y: 618, size: 296 },
} as const;

const arrive = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) } as const;
const text = { position: 'absolute', fontFamily: FONT.body, fontWeight: 900, color: BRAND.paper } as const;

export const ChannelEndScreen: React.FC<{ covers: string[] }> = ({ covers }) => {
  const frame = useCurrentFrame();
  const enter = (delay: number) => interpolate(frame, [delay, delay + 20], [0, 1], arrive);
  const rise = (delay: number) => ({ opacity: enter(delay), transform: `translateY(${(1 - enter(delay)) * 30}px)` });
  const { videos, subscribe } = END_SCREEN_SLOTS;

  return (
    <AbsoluteFill style={{ background: '#0E090B', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `scale(${1.02 + frame * 0.00008})` }}>
        <ShelfWall covers={covers} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: BRAND.black, opacity: interpolate(frame, [0, 45], [0.45, 0.84], arrive) }} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 71%, ${BRAND.redDark}66, transparent 36%)` }} />

      <div style={{ ...text, top: 56, width: '100%', textAlign: 'center', fontSize: 66, letterSpacing: 6, ...rise(6) }}>
        CURTIU O <span style={{ color: BRAND.red }}>VÍDEO?</span>
      </div>
      {videos.map((slot, i) => (
        <div key={slot.label} style={rise(14 + i * 6)}>
          <div style={{ ...text, left: slot.x, top: slot.y - 46, fontSize: 30, letterSpacing: 5 }}>{slot.label}</div>
          <div style={{ position: 'absolute', left: slot.x, top: slot.y, width: slot.width, height: slot.height, boxSizing: 'border-box', background: 'rgba(7,8,10,.9)', border: `4px solid ${BRAND.red}`, boxShadow: '0 24px 60px rgba(0,0,0,.7)' }} />
        </div>
      ))}
      <div style={{ position: 'absolute', left: subscribe.x, top: subscribe.y, opacity: enter(24), transform: `scale(${0.85 + 0.15 * enter(24)})`, filter: `drop-shadow(0 0 36px ${BRAND.red}88)` }}>
        <MangaAtlasLogo size={subscribe.size} t={frame - 24} />
      </div>
      <div style={{ ...text, right: 1920 - subscribe.x + 54, top: subscribe.y + 106, fontSize: 36, letterSpacing: 4, textAlign: 'right', lineHeight: 1.35, ...rise(32) }}>
        INSCREVA-SE<br />NO CANAL <span style={{ color: BRAND.red }}>▶</span>
      </div>
      <div style={{ ...text, left: subscribe.x + subscribe.size + 54, top: subscribe.y + 106, fontSize: 36, letterSpacing: 4, lineHeight: 1.35, ...rise(32) }}>
        INSTAGRAM<br /><span style={{ color: BRAND.red }}>@mangaatlas</span>
      </div>
      <div style={{ ...text, top: 975, width: '100%', textAlign: 'center', fontSize: 30, letterSpacing: 7, ...rise(40) }}>
        NOTÍCIAS <span style={{ color: BRAND.red }}>•</span> ANÁLISES <span style={{ color: BRAND.red }}>•</span> RECOMENDAÇÕES
      </div>
      <Audio src={staticFile('audio/brand/final-tema.wav')} />
    </AbsoluteFill>
  );
};
