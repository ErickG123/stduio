import React from 'react';
import { BRAND, FONT } from '../theme/tokens';

export const MangaEditorialCard: React.FC<{ kicker: string; title: string; body?: string; source?: string; accent?: string }> = ({ kicker, title, body, source, accent = BRAND.magenta }) => (
  <div style={{ width: 860, border: `2px solid ${accent}`, borderRadius: 16, padding: 34, background: 'rgba(7,8,10,.94)', boxShadow: `0 0 24px ${accent}55`, fontFamily: FONT.body }}>
    <div style={{ color: accent, fontSize: 24, letterSpacing: 4, fontWeight: 900 }}>{kicker}</div>
    <div style={{ color: BRAND.paper, fontFamily: FONT.display, fontWeight: 900, fontSize: 66, lineHeight: 1, marginTop: 18 }}>{title}</div>
    {body ? <div style={{ color: BRAND.secondary, fontSize: 30, lineHeight: 1.3, marginTop: 20 }}>{body}</div> : null}
    {source ? <div style={{ color: BRAND.yellow, fontSize: 19, fontWeight: 700, marginTop: 18 }}>FONTE: {source}</div> : null}
  </div>
);
