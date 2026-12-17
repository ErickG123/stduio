import React from 'react';
import { Img, staticFile } from 'remotion';

export const CircleLogo: React.FC<{ size: number; shadow?: boolean }> = ({ size, shadow = true }) => {
  return <Img src={staticFile('brand/manga-atlas-logo-circular.png')}
    style={{ width:size, height:size, objectFit:'contain', flexShrink:0,
      filter: shadow ? 'drop-shadow(0 12px 24px rgba(0,0,0,.55))' : undefined }} />;
};
