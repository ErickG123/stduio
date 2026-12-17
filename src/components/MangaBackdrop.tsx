import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { BRAND, BrandVariant, VARIANTS } from '../theme/tokens';

export const MangaBackdrop: React.FC<{ energetic?: boolean; variant?: BrandVariant }> = ({ energetic = false, variant = 'colecao' }) => {
  const frame = useCurrentFrame();
  const theme = VARIANTS[variant];
  const bold = energetic || theme.effects === 'bold';
  const drift = interpolate(frame, [0, 150], [0, -65], { extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ overflow: 'hidden', background: theme.background }}>
    <AbsoluteFill style={{
      background: `radial-gradient(circle at 80% 28%, ${BRAND.redDark}${bold ? '38' : '20'}, transparent 42%), radial-gradient(circle at 10% 85%, ${theme.accent}${bold ? '18' : '0A'}, transparent 40%), ${theme.background}`
    }}/>
    <div style={{ position:'absolute', inset:-110, opacity:bold?0.28:0.17, transform:`translateX(${drift}px)`,
      backgroundImage:'radial-gradient(circle, #D4D4D4 1.8px, transparent 2px)', backgroundSize:'18px 18px',
      maskImage:'linear-gradient(110deg, black, transparent 42%, transparent 66%, black)' }} />
    <div style={{ position:'absolute', top:-90, left:-280, width:900, height:160, transform:'rotate(-21deg)', background: bold ? theme.accent : BRAND.red, opacity: energetic?0.88:0.44 }}/>
    <div style={{ position:'absolute', bottom:-130, right:-320, width:960, height:160, transform:'rotate(-21deg)', background: BRAND.redDark, opacity:bold?0.84:0.58 }}/>
    <div style={{ position:'absolute', inset:0, opacity:bold?0.2:0.1, backgroundImage:'repeating-linear-gradient(145deg, transparent 0px, transparent 160px, #FFF 161px, transparent 162px)' }}/>
  </AbsoluteFill>;
};
