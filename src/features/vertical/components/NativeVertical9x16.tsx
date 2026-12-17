import React from 'react';
import { AbsoluteFill, OffthreadVideo, staticFile } from 'remotion';
import { CircleLogo } from '../../../components/CircleLogo';
import { BRAND, FONT } from '../../../theme/tokens';
import { MangaAtlasCaptions } from '../../captions/components/MangaAtlasCaptions';
import { VERTICAL_PRESETS } from '../config/presets';
import type { NativeVerticalManifest } from '../types/clip-manifest';

export const NativeVertical9x16: React.FC<{ manifest: NativeVerticalManifest; showSafeArea?: boolean }> = ({ manifest, showSafeArea = false }) => {
  const preset = VERTICAL_PRESETS[manifest.preset];
  const source = manifest.sourcePath ? staticFile(manifest.sourcePath) : null;
  return <AbsoluteFill style={{ background: BRAND.black, overflow: 'hidden' }}>
    {source ? <OffthreadVideo src={source} style={{ width: '100%', height: '100%', objectFit: 'cover' }}/> : <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: 90, boxSizing: 'border-box', background: 'radial-gradient(circle at 70% 20%, #FF293E33, transparent 45%), #07080A' }}>
      <div style={{ color: BRAND.yellow, fontFamily: FONT.body, fontWeight: 900, letterSpacing: 3, fontSize: 27 }}>VERTICAL NATIVO • {manifest.preset.toUpperCase()}</div>
      <div style={{ color: BRAND.paper, fontFamily: FONT.display, fontSize: 82, fontWeight: 900, textAlign: 'center', marginTop: 26, lineHeight: 1 }}>{manifest.hook}</div>
      <div style={{ color: BRAND.secondary, fontFamily: FONT.body, fontSize: 25, marginTop: 28 }}>DEMONSTRAÇÃO DE TEMPLATE</div>
    </AbsoluteFill>}
    <div style={{ position: 'absolute', top: 70, left: 72 }}><CircleLogo size={96} shadow={false}/></div>
    <MangaAtlasCaptions captions={manifest.captions} preset={manifest.captionPreset ?? preset.caption} platform={manifest.safeAreaPlatform} mode={manifest.wordTimingsAvailable ? 'word' : 'block'} wordTimingsAvailable={manifest.wordTimingsAvailable} showSafeArea={showSafeArea}/>
  </AbsoluteFill>;
};
