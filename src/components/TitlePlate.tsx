import React from 'react';
import { BRAND, BrandVariant, FONT, VARIANTS } from '../theme/tokens';

export const TitlePlate: React.FC<{ kicker: string; title: string; subtitle?: string; compact?: boolean; variant?: BrandVariant }> = ({ kicker, title, subtitle, compact = false, variant = 'colecao' }) => {
  const theme = VARIANTS[variant];
  return <div style={{ display:'flex', flexDirection:'column', alignItems:'flex-start', gap:16, maxWidth:'87%' }}>
    <div style={{ display:'inline-block', color:variant === 'shorts' ? BRAND.black : BRAND.paper, background:theme.accent,
      fontFamily:FONT.body, fontWeight:900, fontSize:compact?24:34, padding:'10px 24px',
      transform:'skewX(-8deg)', letterSpacing:2 }}>{kicker}</div>
    <div style={{ color:BRAND.paper, fontFamily:FONT.display, fontWeight:900,
      fontStyle:'italic', fontSize:compact?66:108, lineHeight:0.98,
      textShadow:'8px 10px 0px #000, 2px 2px 12px #000' }}>{title}</div>
    {subtitle ? <div style={{ color:BRAND.yellow, fontFamily:FONT.body,
      fontSize:compact?27:38, fontWeight:900 }}>{subtitle}</div> : null}
  </div>;
};
