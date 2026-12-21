import React, { useMemo } from 'react';
import { createTikTokStyleCaptions, type Caption } from '@remotion/captions';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { BRAND, FONT } from '../../../theme/tokens';
import { CAPTION_PRESETS, CAPTION_SAFE_AREAS, COLLECTION_CAPTION_STYLE } from '../config/presets';
import type { CaptionPlatform, CaptionPresetName } from '../types/captions';

export type MangaAtlasCaptionsProps = {
  captions: Caption[];
  preset?: CaptionPresetName;
  platform?: CaptionPlatform;
  mode?: 'block' | 'word';
  wordTimingsAvailable?: boolean;
  showSafeArea?: boolean;
  appearance?: 'plain' | 'collection';
  bottomOffset?: number;
};

export const MangaAtlasCaptions: React.FC<MangaAtlasCaptionsProps> = ({
  captions,
  preset = 'shorts',
  platform = 'youtube-shorts',
  mode = 'block',
  wordTimingsAvailable = false,
  showSafeArea = false,
  appearance = 'plain',
  bottomOffset,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const style = CAPTION_PRESETS[preset];
  const safe = CAPTION_SAFE_AREAS[platform];
  const nowMs = (frame / fps) * 1000;
  const activeCaption = captions.find((caption) => caption.startMs <= nowMs && nowMs < caption.endMs);
  const wordPages = useMemo(() => {
    if (mode !== 'word' || !wordTimingsAvailable || captions.length === 0) return [];
    return createTikTokStyleCaptions({
      captions,
      combineTokensWithinMilliseconds: style.wordCombineMs,
      breakOnSilenceAfterMilliseconds: 650,
    }).pages;
  }, [captions, mode, style.wordCombineMs, wordTimingsAvailable]);
  const activePage = wordPages.find((page) => page.startMs <= nowMs && nowMs < page.startMs + page.durationMs);
  const wordScale = interpolate(activeCaption ? Math.min((nowMs - activeCaption.startMs) / 100, 1) : 1, [0, 1], [0.98, 1]);
  const symmetricInset = Math.max(safe.left, safe.right);
  const left = ((appearance === 'collection' ? symmetricInset : safe.left) / 1080) * width;
  const right = ((appearance === 'collection' ? symmetricInset : safe.right) / 1080) * width;
  const bottom = bottomOffset ?? (preset === 'long' ? safe.bottom : Math.max(safe.bottom, style.bottomOffsetRatio * height));
  const highlight = style.highlight === 'yellow' ? BRAND.yellow : BRAND.red;
  const collectionOpacity = activeCaption ? Math.max(0, Math.min(1, (nowMs - activeCaption.startMs) / COLLECTION_CAPTION_STYLE.fadeMs, (activeCaption.endMs - nowMs) / COLLECTION_CAPTION_STYLE.fadeMs)) : 0;

  return <AbsoluteFill style={{ pointerEvents: 'none' }}>
    {showSafeArea ? <div style={{ position: 'absolute', top: safe.top, right: safe.right, bottom: safe.bottom, left: safe.left, border: '2px dashed rgba(255,230,45,.85)', background: 'rgba(255,230,45,.035)' }} /> : null}
    {mode === 'word' && wordTimingsAvailable && activePage ? <div style={{
      position: 'absolute', left, right, bottom, display: 'flex', justifyContent: 'center', flexWrap: 'wrap',
      fontFamily: FONT.body, fontSize: style.fontSize, lineHeight: 1.16, fontWeight: 900, textAlign: 'center',
      textShadow: '0 3px 0 #000, 2px 0 5px #000, -2px 0 5px #000, 0 0 12px #000', transform: `scale(${wordScale})`,
    }}>
      {activePage.tokens.map((token, index) => {
        const isActive = token.fromMs <= nowMs && nowMs < token.toMs;
        return <span key={`${token.fromMs}-${index}`} style={{ color: isActive ? highlight : BRAND.paper, marginRight: '0.28em' }}>{token.text.trim()}</span>;
      })}
    </div> : null}
    {(mode === 'block' || !wordTimingsAvailable) && activeCaption ? <div style={{
      position: 'absolute', left, right, bottom, display: 'flex', justifyContent: 'center',
      fontFamily: FONT.body, fontSize: appearance === 'collection' ? COLLECTION_CAPTION_STYLE.fontSize : style.fontSize, lineHeight: 1.18, fontWeight: 900, textAlign: 'center',
      color: BRAND.paper, whiteSpace: 'pre-line', textShadow: '0 3px 0 #000, 2px 0 5px #000, -2px 0 5px #000, 0 0 14px #000',
      opacity: appearance === 'collection' ? collectionOpacity : (style.animation === 'fade' ? interpolate(nowMs - activeCaption.startMs, [0, 100], [0.65, 1], { extrapolateRight: 'clamp' }) : 1),
    }}><div style={appearance === 'collection' ? { background: COLLECTION_CAPTION_STYLE.background, padding: COLLECTION_CAPTION_STYLE.padding, borderRadius: COLLECTION_CAPTION_STYLE.borderRadius, maxWidth: '100%', minWidth: 0, boxSizing: 'border-box' } : undefined}>{activeCaption.text}</div></div> : null}
  </AbsoluteFill>;
};
