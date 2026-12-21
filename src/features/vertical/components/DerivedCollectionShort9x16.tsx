import React from 'react';
import { AbsoluteFill, Freeze, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { CircleLogo } from '../../../components/CircleLogo';
import { BRAND, FONT } from '../../../theme/tokens';
import { MangaAtlasCaptions } from '../../captions/components/MangaAtlasCaptions';
import { COLLECTION_SHORT_LAYOUT as LAYOUT } from '../config/collection-short';
import type { ClipManifest } from '../types/clip-manifest';
import { contentRectGeometry, derivedFrameDurations } from '../utils/derived-layout.mjs';

const Visual: React.FC<{ manifest: ClipManifest; muted?: boolean }> = ({ manifest, muted = false }) => {
  const { width, fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const { source, crop } = manifest;
  const rect = crop.contentRect ?? [0, 0, source.width, source.height];
  const geometry = contentRectGeometry(rect, source.width, source.height, width);
  const path = staticFile(source.path);
  const startFrom = Math.round(source.sourceInMs * source.fps / 1000);
  const endAt = Math.round(source.sourceOutMs * source.fps / 1000);
  const support = manifest.presentation?.coverSupport;
  const supportOpacity = support ? interpolate(frame * 1000 / fps, [support.startSeconds * 1000, support.startSeconds * 1000 + LAYOUT.support.fadeMs], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 0;
  return <AbsoluteFill>
    <OffthreadVideo src={path} startFrom={startFrom} endAt={endAt} muted style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(35px) brightness(.22)', transform: 'scale(1.12)' }}/>
    <div style={{ position: 'absolute', left: 0, top: LAYOUT.foregroundTop + (LAYOUT.foregroundHeight - geometry.height) / 2, width, height: geometry.height, overflow: 'hidden' }}>
      <OffthreadVideo src={path} startFrom={startFrom} endAt={endAt} muted={muted} style={{ position: 'absolute', width: geometry.videoWidth, height: geometry.videoHeight, left: geometry.left, top: geometry.top }}/>
      {support && supportOpacity > 0 ? <AbsoluteFill style={{ opacity: supportOpacity, alignItems: 'center', justifyContent: 'center', background: 'rgba(7,8,10,.94)' }}>
        <Img src={staticFile(support.path)} style={{ height: geometry.height - LAYOUT.support.imageInset * 2, maxWidth: width - 120, objectFit: 'contain', filter: 'drop-shadow(0 12px 24px #0008)' }}/>
      </AbsoluteFill> : null}
    </div>
  </AbsoluteFill>;
};

const Opening: React.FC<{ text: string; seconds: number; workTitle?: string }> = ({ text, seconds, workTitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const time = frame * 1000 / fps;
  const fade = LAYOUT.title.fadeMs;
  const opacity = Math.max(0, Math.min(1, time / fade, (seconds * 1000 - time) / fade));
  if (workTitle) return <div style={{ position: 'absolute', left: LAYOUT.header.left, right: LAYOUT.header.right, top: LAYOUT.header.top, height: LAYOUT.header.height, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: LAYOUT.header.gap, color: BRAND.paper, fontFamily: FONT.body, textAlign: 'center', whiteSpace: 'pre-line', textShadow: '0 3px 12px #000', opacity }}>
    <div style={{ fontSize: LAYOUT.header.workFontSize, fontWeight: 900, lineHeight: 1.12 }}>{workTitle}</div>
    <div style={{ width: LAYOUT.title.accentWidth, height: 6, background: BRAND.red, flexShrink: 0 }}/>
    <div style={{ fontSize: LAYOUT.header.topicFontSize, fontWeight: 700, lineHeight: 1.16, color: BRAND.secondary }}>{text}</div>
  </div>;
  return <div style={{ position: 'absolute', left: LAYOUT.title.left, right: LAYOUT.title.right, top: LAYOUT.title.top, height: LAYOUT.title.height, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 24, color: BRAND.paper, fontFamily: FONT.body, fontWeight: 900, fontSize: LAYOUT.title.fontSize, lineHeight: 1.12, textAlign: 'center', whiteSpace: 'pre-line', textShadow: '0 3px 12px #000', opacity }}>
    <div>{text}</div>
    <div style={{ width: LAYOUT.title.accentWidth, height: 6, background: BRAND.red, flexShrink: 0 }}/>
  </div>;
};

const EndCard: React.FC<{ manifest: ClipManifest; mainFrames: number }> = ({ manifest, mainFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const opacity = interpolate(frame, [0, LAYOUT.cta.fadeMs * fps / 1000], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const presentation = manifest.presentation;
  return <AbsoluteFill>
    <Freeze frame={mainFrames - 1}><Visual manifest={manifest} muted/></Freeze>
    <AbsoluteFill style={{ background: 'rgba(7,8,10,.9)' }}/>
    <AbsoluteFill style={{ opacity, color: BRAND.paper, fontFamily: FONT.body, textAlign: 'center' }}>
      <div style={{ position: 'absolute', top: LAYOUT.cta.brandTop, left: LAYOUT.cta.left, right: LAYOUT.cta.right, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 20 }}>
        <CircleLogo size={LAYOUT.cta.logoSize} shadow={false}/>
        <div style={{ fontSize: 36, fontWeight: 700 }}>{presentation?.ctaHandle ?? '@mangaatlas'}</div>
      </div>
      {presentation?.fullVideoCtaAuthorized ? <div style={{ position: 'absolute', top: LAYOUT.cta.headingTop, left: LAYOUT.cta.left, right: LAYOUT.cta.right, fontSize: 72, fontWeight: 900, whiteSpace: 'pre-line', lineHeight: 1.12 }}>{presentation.fullVideoCtaLabel ?? 'Vídeo completo\nno canal'}</div> : null}
      <div style={{ position: 'absolute', top: LAYOUT.cta.questionTop, left: LAYOUT.cta.left, right: LAYOUT.cta.right, fontSize: 43, lineHeight: 1.3, fontWeight: 700, whiteSpace: 'pre-line' }}>{presentation?.ctaQuestion}</div>
      <div style={{ position: 'absolute', top: LAYOUT.cta.engagementTop, left: LAYOUT.cta.left, right: LAYOUT.cta.right, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26 }}>
        <div style={{ width: 84, height: 6, background: BRAND.red }}/>
        <div style={{ fontSize: 30, fontWeight: 700, letterSpacing: 2 }}>CURTA · COMENTE · SIGA</div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

export const DerivedCollectionShort9x16: React.FC<{ manifest: ClipManifest; showSafeArea?: boolean }> = ({ manifest, showSafeArea = false }) => {
  const { fps } = useVideoConfig();
  const { mainFrames, postRollFrames } = derivedFrameDurations(manifest, fps);
  return <AbsoluteFill style={{ background: BRAND.black, overflow: 'hidden' }}>
    <Sequence durationInFrames={mainFrames}>
      <Visual manifest={manifest}/>
      <Opening text={manifest.editorial.hook} workTitle={manifest.presentation?.workTitle} seconds={manifest.presentation?.persistentHeader ? mainFrames / fps : (manifest.presentation?.openingTitleSeconds ?? 3.5)}/>
      <MangaAtlasCaptions captions={manifest.captions.cues} preset={manifest.captions.preset} platform="youtube-shorts" mode="block" appearance="collection" bottomOffset={LAYOUT.captionBottom} wordTimingsAvailable={manifest.captions.wordTimingsAvailable} showSafeArea={showSafeArea}/>
    </Sequence>
    {postRollFrames > 0 ? <Sequence from={mainFrames} durationInFrames={postRollFrames}><EndCard manifest={manifest} mainFrames={mainFrames}/></Sequence> : null}
  </AbsoluteFill>;
};
