import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { MangaBackdrop } from '../components/MangaBackdrop';
import { CircleLogo } from '../components/CircleLogo';
import { AudioIdentity } from '../components/AudioIdentity';
import { BRAND, FONT } from '../theme/tokens';

type ArtDirection = 'clean' | 'dynamic';
export const Intro: React.FC<{ vertical?: boolean; bumper?: boolean; artDirection?: ArtDirection }> = ({ vertical = false, bumper = false, artDirection = 'dynamic' }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const logoIn = spring({ frame: frame - (bumper ? 2 : 46), fps, config: { damping: 16, stiffness: 100, mass: 0.7 } });
  const panelReveal = interpolate(frame, [0, 12, 42], [1.2, 1, 0.98], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const lockupOpacity = bumper ? 0 : interpolate(frame, [76, 88, 105, 107], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const exit = interpolate(frame, [100, 107], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const panelOpacity = interpolate(frame, [0, 10, 50], [0.35, 1, 0.72], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const logoSize = vertical ? Math.min(width * 0.52, 560) : Math.min(height * 0.5, 520);
  const stripeHeight = vertical ? 220 : 150;
  const stripeWidth = vertical ? width * 1.5 : width * 0.72;
  const audioCue = bumper ? 'bumper' : 'signature';

  return <AbsoluteFill style={{ background: BRAND.black, overflow: 'hidden', opacity: exit }}>
    <MangaBackdrop energetic={artDirection === 'dynamic'} variant={artDirection === 'dynamic' ? 'news' : 'colecao'}/>
    <div style={{ position: 'absolute', inset: 0, opacity: panelOpacity, transform: `scale(${panelReveal})` }}>
      <div style={{ position: 'absolute', top: vertical ? '13%' : '18%', left: vertical ? '-22%' : '-12%', width: stripeWidth, height: stripeHeight, transform: `rotate(-18deg) translateX(${interpolate(frame, [0, 42], [-width * 0.3, 0], { extrapolateRight: 'clamp' })}px)`, clipPath: 'polygon(0 6%, 100% 0, 91% 94%, 0 100%)', background: artDirection === 'dynamic' ? 'linear-gradient(110deg, #B90822, #FF293E 55%, #FF3DCF)' : 'linear-gradient(110deg, #B90822, #FF293E 70%, #F7F6F7)' }}/>
      <div style={{ position: 'absolute', bottom: vertical ? '16%' : '12%', right: vertical ? '-26%' : '-8%', width: stripeWidth * 0.92, height: stripeHeight * 0.82, transform: `rotate(-18deg) translateX(${interpolate(frame, [0, 44], [width * 0.3, 0], { extrapolateRight: 'clamp' })}px)`, clipPath: 'polygon(8% 0, 100% 8%, 100% 100%, 0 90%)', background: artDirection === 'dynamic' ? 'linear-gradient(95deg, #F7F6F7 0%, #FFE62D 30%, #FF293E 68%, #B90822)' : 'linear-gradient(95deg, #F7F6F7 0%, #FF293E 58%, #B90822)' }}/>
      {artDirection === 'dynamic' ? <div style={{ position: 'absolute', inset: '8%', border: '1px solid rgba(255,61,207,.48)', clipPath: 'polygon(0 0, 100% 4%, 97% 100%, 4% 95%)' }}/> : null}
      <div style={{ position: 'absolute', top: vertical ? '28%' : '23%', left: vertical ? '9%' : '11%', width: vertical ? '82%' : '29%', height: vertical ? '16%' : '54%', border: `2px solid rgba(247,246,247,${artDirection === 'dynamic' ? 0.42 : 0.2})`, transform: `translateY(${interpolate(frame, [12, 48], [32, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}px)`, background: 'radial-gradient(circle, rgba(255,255,255,.46) 1px, transparent 1.8px)', backgroundSize: '13px 13px', maskImage: 'linear-gradient(130deg,black,transparent 74%)' }}/>
    </div>
    <AbsoluteFill style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: vertical ? 26 : 22, opacity: interpolate(frame, [38, 56], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) }}>
      <div style={{ transform: `translateY(${(1 - logoIn) * 38}px) scale(${0.86 + logoIn * 0.14})`, opacity: logoIn, filter: artDirection === 'dynamic' ? `drop-shadow(0 0 28px ${BRAND.red}88) drop-shadow(0 12px 30px #000)` : 'drop-shadow(0 10px 24px #000)' }}>
        <CircleLogo size={logoSize} shadow={false}/>
      </div>
      {!bumper ? <div style={{ color: BRAND.paper, fontFamily: FONT.body, fontSize: vertical ? 25 : 32, fontWeight: 900, textAlign: 'center', letterSpacing: vertical ? 1.5 : 3, padding: '0 34px', opacity: lockupOpacity }}>
        NOTÍCIAS <span style={{ color: BRAND.red }}>•</span> ANÁLISES <span style={{ color: BRAND.red }}>•</span> RECOMENDAÇÕES
      </div> : null}
    </AbsoluteFill>
    <div style={{ position: 'absolute', left: width * (vertical ? 0.14 : 0.18), bottom: height * 0.1, width: width * (vertical ? 0.72 : 0.64), height: 4, background: BRAND.red, transform: `scaleX(${interpolate(frame, [50, 80], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })})`, transformOrigin: 'left', opacity: 0.8 }}/>
    <AudioIdentity cue={audioCue}/>
  </AbsoluteFill>;
};
