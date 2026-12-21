import React from 'react';
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame } from 'remotion';
import { CircleLogo } from '../../../components/CircleLogo';
import { BRAND, FONT, FPS } from '../../../theme/tokens';
import { MangaAtlasCaptions } from '../../captions/components/MangaAtlasCaptions';
import { focusAtFrame } from '../utils/crop.mjs';
import type { ClipManifest } from '../types/clip-manifest';
import { DerivedCollectionShort9x16 } from './DerivedCollectionShort9x16';

export const DerivedShort9x16: React.FC<{ manifest: ClipManifest; showSafeArea?: boolean }> = (props) => props.manifest.presentation?.style === 'collection' ? <DerivedCollectionShort9x16 {...props}/> : <LegacyDerivedShort {...props}/>;

const LegacyDerivedShort: React.FC<{ manifest: ClipManifest; showSafeArea?: boolean }> = ({ manifest, showSafeArea = false }) => {
  const frame = useCurrentFrame();
  const focus = focusAtFrame(manifest.crop.keyframes, frame);
  const { source, crop, editorial, captions } = manifest;
  const startFrom = Math.round((source.sourceInMs / 1000) * (source.fps || FPS));
  const endAt = Math.round((source.sourceOutMs / 1000) * (source.fps || FPS));
  const videoPath = source.path ? staticFile(source.path) : null;

  return <AbsoluteFill style={{ background: BRAND.black, overflow: 'hidden' }}>
    {videoPath && crop.mode === 'blurred-background' ? <>
      <OffthreadVideo src={videoPath} startFrom={startFrom} endAt={endAt} muted style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(.32) scale(1.12)' }}/>
      <OffthreadVideo src={videoPath} startFrom={startFrom} endAt={endAt} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'contain' }}/>
    </> : null}
    {videoPath && (crop.mode === 'crop-fixed' || crop.mode === 'crop-dynamic') ? <OffthreadVideo
      src={videoPath} startFrom={startFrom} endAt={endAt}
      style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${focus.x}% ${focus.y}%` }}
    /> : null}
    {crop.mode === 'editorial-card' || !videoPath ? <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', padding: 96, boxSizing: 'border-box', background: 'radial-gradient(circle at 80% 20%, #B9082233, transparent 48%), #07080A' }}>
      <div style={{ position: 'absolute', inset: 48, border: `2px solid ${BRAND.red}`, opacity: 0.7 }}/>
      <div style={{ color: BRAND.yellow, fontFamily: FONT.body, fontWeight: 900, fontSize: 28, letterSpacing: 3, marginBottom: 24 }}>MANGÁ ATLAS • SHORT DERIVADO</div>
      <div style={{ color: BRAND.paper, fontFamily: FONT.display, fontWeight: 900, fontSize: 82, textAlign: 'center', lineHeight: 0.98, textShadow: '0 8px 18px #000' }}>{editorial.hook}</div>
      <div style={{ color: BRAND.secondary, fontFamily: FONT.body, fontSize: 25, marginTop: 30 }}>PRÉVIA — CROP E TEXTO PENDENTES DE REVISÃO</div>
    </AbsoluteFill> : null}
    <div style={{ position: 'absolute', top: 70, left: 72, opacity: 0.9 }}><CircleLogo size={96} shadow={false}/></div>
    <MangaAtlasCaptions captions={captions.cues} preset={captions.preset} platform="youtube-shorts" mode={captions.wordTimingsAvailable ? 'word' : 'block'} wordTimingsAvailable={captions.wordTimingsAvailable} showSafeArea={showSafeArea}/>
    <div style={{ position: 'absolute', bottom: 74, left: 72, right: 72, color: BRAND.paper, fontFamily: FONT.body, fontSize: 22, fontWeight: 800, textAlign: 'center', textShadow: '0 2px 6px #000' }}>ASSISTA AO VÍDEO COMPLETO NO MANGÁ ATLAS</div>
  </AbsoluteFill>;
};
