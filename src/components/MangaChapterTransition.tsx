import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { BRAND, FONT } from '../theme/tokens';

export const MangaChapterTransition: React.FC<{ title: string; kicker?: string; accent?: string }> = ({ title, kicker = 'PRÓXIMO CAPÍTULO', accent = BRAND.red }) => {
  const frame = useCurrentFrame();
  const reveal = interpolate(frame, [0, 12, 28], [-120, 0, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const opacity = interpolate(frame, [0, 8, 34, 44], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ justifyContent: 'center', overflow: 'hidden', background: 'rgba(7,8,10,.88)', opacity }}>
    <div style={{ position: 'absolute', left: `${reveal - 110}%`, top: '46%', width: '140%', height: 18, background: accent, transform: 'rotate(-8deg)' }}/>
    <div style={{ position: 'relative', marginLeft: 130, borderLeft: `10px solid ${accent}`, padding: '22px 34px', fontFamily: FONT.body }}>
      <div style={{ fontSize: 22, color: BRAND.yellow, letterSpacing: 4, fontWeight: 900 }}>{kicker}</div>
      <div style={{ fontSize: 68, color: BRAND.paper, fontFamily: FONT.display, fontWeight: 900, lineHeight: 1, marginTop: 10 }}>{title}</div>
    </div>
  </AbsoluteFill>;
};
