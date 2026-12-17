import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { MangaBackdrop } from '../components/MangaBackdrop';
import { CircleLogo } from '../components/CircleLogo';
import { BRAND, FONT } from '../theme/tokens';

export const ShortDemo: React.FC = () => {
  const frame=useCurrentFrame();
  const opacity=interpolate(frame,[0,12],[0,1],{extrapolateRight:'clamp'});
  return <AbsoluteFill>
    <MangaBackdrop energetic variant="shorts"/>
    <AbsoluteFill style={{display:'flex',alignItems:'center',justifyContent:'center',flexDirection:'column',gap:35, padding:75,boxSizing:'border-box',opacity}}>
      <CircleLogo size={245}/>
      <div style={{fontFamily:FONT.display,fontSize:105,color:BRAND.paper,fontStyle:'italic',textAlign:'center',lineHeight:0.97}}>
        COLEÇÃO<br/>JAPONESA<br/>COMPLETA!
      </div>
      <div style={{fontFamily:FONT.body,fontSize:43,color:BRAND.yellow,fontWeight:900,textAlign:'center'}}>YURU CAMP — 1 A 19</div>
      <div style={{background:BRAND.red,padding:'16px 28px',fontFamily:FONT.body,fontSize:34,color:BRAND.paper,fontWeight:900}}>VEJA NO MANGÁ ATLAS</div>
    </AbsoluteFill>
  </AbsoluteFill>;
};
