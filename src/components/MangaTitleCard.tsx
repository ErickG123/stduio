import React from 'react';
import { BRAND, FONT, SPACE } from '../theme/tokens';

export type MangaTitleCardProps = { title: string; author?: string; publisher?: string; volume?: string; genre?: string; year?: string | number; variant?: 'clean' | 'dynamic' };

export const MangaTitleCard: React.FC<MangaTitleCardProps> = ({ title, author, publisher, volume, genre, year, variant = 'clean' }) => (
  <div style={{ maxWidth: 900, padding: variant === 'clean' ? 28 : 36, borderLeft: `8px solid ${BRAND.red}`, background: variant === 'clean' ? 'rgba(7,8,10,.88)' : 'linear-gradient(110deg, rgba(7,8,10,.96), rgba(24,27,33,.92))', boxShadow: '0 16px 36px rgba(0,0,0,.42)', fontFamily: FONT.body }}>
    <div style={{ color: BRAND.red, fontSize: 22, letterSpacing: 3, fontWeight: 900, marginBottom: SPACE.sm }}>MANGÁ ATLAS • OBRA</div>
    <div style={{ color: BRAND.paper, fontFamily: FONT.display, fontSize: 68, lineHeight: 0.98, fontWeight: 900 }}>{title}</div>
    <div style={{ color: BRAND.secondary, fontSize: 25, fontWeight: 700, marginTop: SPACE.md }}>{[author, publisher, volume, genre, year].filter(Boolean).join('  •  ')}</div>
  </div>
);
