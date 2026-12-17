import React from 'react';
import { AbsoluteFill, OffthreadVideo, staticFile } from 'remotion';
import { BRAND, FONT } from '../theme/tokens';

export const MangaCollectionShowcase: React.FC<{ video?: string; title: string; subtitle?: string; vertical?: boolean }> = ({ video, title, subtitle, vertical = false }) => {
  return <AbsoluteFill style={{ background: BRAND.black, overflow: 'hidden' }}>
    {video ? <OffthreadVideo src={staticFile(video)} style={{ width: '100%', height: '100%', objectFit: 'contain' }}/> : <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 50%, #181B21, #07080A)' }}/>}
    {!video ? <div style={{ position: 'absolute', inset: 48, border: `2px dashed ${BRAND.red}`, opacity: 0.65 }}/> : null}
    <div style={{ position: 'absolute', left: vertical ? 64 : 100, right: vertical ? 64 : 100, bottom: vertical ? 250 : 100, padding: 22, background: 'linear-gradient(90deg, rgba(7,8,10,.88), rgba(7,8,10,.12))', fontFamily: FONT.body }}>
      <div style={{ color: BRAND.paper, fontSize: vertical ? 42 : 48, fontWeight: 900 }}>{title}</div>
      {subtitle ? <div style={{ color: BRAND.yellow, fontSize: vertical ? 26 : 30, fontWeight: 700, marginTop: 10 }}>{subtitle}</div> : null}
    </div>
  </AbsoluteFill>;
};
