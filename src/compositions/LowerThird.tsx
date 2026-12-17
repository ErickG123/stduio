import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { BRAND, FONT } from '../theme/tokens';

export type LowerThirdProps = {
  title?: string;
  work?: string;
  volume?: string;
  publisher?: string;
  variant?: 'colecao' | 'news' | 'shorts';
};

export const LowerThird: React.FC<LowerThirdProps> = ({
  title = 'MANGÁ ATLAS',
  work = 'COLEÇÃO',
  volume,
  publisher,
  variant = 'colecao',
}) => {
  const frame=useCurrentFrame();
  const {durationInFrames,width,height}=useVideoConfig();
  const scale = width < height ? 0.64 : 1;
  const accent = variant === 'shorts' ? BRAND.yellow : variant === 'news' ? BRAND.magenta : BRAND.red;
  const x=interpolate(frame,[0,10, durationInFrames-12,durationInFrames-1],[-950,0,0,-950],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const metadata = [work, volume, publisher].filter(Boolean).join('  •  ');

  return <AbsoluteFill style={{pointerEvents:'none'}}>
    <div style={{position:'absolute',bottom:height*0.1,left:width*0.055,display:'flex',alignItems:'stretch',transform:`translateX(${x*scale}px) scale(${scale})`,transformOrigin:'left bottom',maxWidth:'88%'}}>
      <div style={{width:12,background:accent,flexShrink:0}}/>
      <div style={{background:'rgba(6,7,8,.9)',padding:'18px 32px',borderBottom:`3px solid ${accent}`,color:BRAND.paper,fontFamily:FONT.body}}>
        {metadata ? <div style={{fontSize:20,color:variant === 'shorts' ? BRAND.yellow : BRAND.secondary,fontWeight:900,letterSpacing:1.6,marginBottom:5}}>{metadata}</div> : null}
        <div style={{fontSize:40,fontWeight:900,lineHeight:1.1}}>{title}</div>
      </div>
    </div>
  </AbsoluteFill>;
};
