import React from 'react';
import { AbsoluteFill, Easing, Sequence, interpolate, useCurrentFrame } from 'remotion';
import { MangaAtlasLogo } from '../components/MangaAtlasLogo';
import { BRAND, FONT } from '../theme/tokens';
import { ShelfWall } from './ChannelIntro';

/** 4,5 s: igual a POST_ROLL em scripts/pipeline/shorts.py. */
export const SHORT_CLOSING_FRAMES = 135;

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const arrive = { ...clamp, easing: Easing.out(Easing.cubic) } as const;
const smooth = { ...clamp, easing: Easing.inOut(Easing.cubic) } as const;

const LOGO_AT = 9;
/** Centros afastados dos botões da direita; a base fica livre para o nome e o título do aplicativo. */
const ACTIONS = [
  { label: 'CURTA', x: 240, at: 48, icon: <path d="M50 81 C22 60 16 46 16 35 C16 23 25 16 34 16 C41 16 47 20 50 27 C53 20 59 16 66 16 C75 16 84 23 84 35 C84 46 78 60 50 81 Z" /> },
  { label: 'COMENTE', x: 515, at: 55, icon: <path fillRule="evenodd" d="M26 18 H74 Q86 18 86 30 V56 Q86 68 74 68 H52 L34 84 V68 H26 Q14 68 14 56 V30 Q14 18 26 18 Z M32 38 V48 H42 V38 Z M45 38 V48 H55 V38 Z M58 38 V48 H68 V38 Z" /> },
  { label: 'INSCREVA-SE', x: 790, at: 62, icon: <><circle cx="41" cy="33" r="16" /><path d="M12 80 C12 62 24 54 41 54 C58 54 70 62 70 80 Z" /><path d="M72 30 H80 V40 H90 V48 H80 V58 H72 V48 H62 V40 H72 Z" /></> },
];

/**
 * Encerramento dos Shorts, no estilo da intro. A pergunta muda a cada Short e entra por cima,
 * no pipeline, entre o nome do canal e os ícones (y 880 a 1170).
 */
export const ShortClosing: React.FC<{ covers: string[] }> = ({ covers }) => {
  const frame = useCurrentFrame();
  const dim = interpolate(frame, [2, 26], [0.25, 0.86], smooth);
  const logo = interpolate(frame, [LOGO_AT, LOGO_AT + 20], [0, 1], arrive);
  const handle = interpolate(frame, [22, 40], [0, 1], arrive);

  return (
    <AbsoluteFill style={{ background: '#0E090B', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `scale(${interpolate(frame, [0, SHORT_CLOSING_FRAMES], [1.1, 1.02], { ...clamp, easing: Easing.out(Easing.cubic) })})` }}>
        {/* Duas estantes empilhadas e deslocadas, para não repetir as mesmas capas em cima e embaixo. */}
        <Sequence from={-16}>
          <div style={{ position: 'absolute', left: -810, top: 1000, width: 1920, height: 1080 }}><ShelfWall covers={covers} /></div>
          <div style={{ position: 'absolute', left: -20, top: -56, width: 1920, height: 1080 }}><ShelfWall covers={covers} /></div>
        </Sequence>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: BRAND.black, opacity: dim }} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 26%, ${BRAND.redDark}88, transparent 40%)`, opacity: logo }} />

      <div style={{ position: 'absolute', left: 300, top: 230, opacity: logo, transform: `scale(${0.82 + 0.18 * logo})`, filter: `drop-shadow(0 0 40px ${BRAND.red}77)` }}>
        {frame >= LOGO_AT ? <MangaAtlasLogo size={480} t={frame - LOGO_AT} /> : null}
      </div>
      <div style={{ position: 'absolute', top: 752, width: '100%', textAlign: 'center', color: BRAND.paper, fontFamily: FONT.body, fontWeight: 700, fontSize: 60, opacity: handle, transform: `translateY(${(1 - handle) * 26}px)` }}>
        <span style={{ color: BRAND.red }}>@</span>mangaatlas
      </div>

      {ACTIONS.map(({ label, x, at, icon }) => {
        const enter = interpolate(frame, [at, at + 18], [0, 1], arrive);
        // Depois de entrar, cada ícone respira uma vez, na mesma ordem.
        const beat = interpolate(frame, [at + 40, at + 48, at + 60], [0, 1, 0], smooth);
        return (
          <div key={label} style={{ position: 'absolute', left: x - 130, top: 1240, width: 260, textAlign: 'center', opacity: enter, transform: `translateY(${(1 - enter) * 44}px)` }}>
            <div style={{ width: 150, height: 150, margin: '0 auto', borderRadius: 75, background: `linear-gradient(${BRAND.red}, ${BRAND.redDark})`, boxShadow: '0 14px 40px rgba(0,0,0,.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.8 + 0.2 * enter + 0.1 * beat})` }}>
              <svg width="92" height="92" viewBox="0 0 100 100" fill={BRAND.paper}>{icon}</svg>
            </div>
            <div style={{ marginTop: 24, color: BRAND.paper, fontFamily: FONT.body, fontWeight: 700, fontSize: 36, letterSpacing: 2, whiteSpace: 'nowrap' }}>{label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
