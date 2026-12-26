import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { MangaAtlasLogo } from '../components/MangaAtlasLogo';
import { BRAND, FONT } from '../theme/tokens';

export const CHANNEL_INTRO_FRAMES = 150;

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const smooth = { ...clamp, easing: Easing.inOut(Easing.cubic) };
const arrive = { ...clamp, easing: Easing.out(Easing.cubic) };
/** Quadro de uma batida forte da música: a estante está cheia e a logo entra. */
const LOGO_AT = 97;
const VOLUME_HEIGHT = 316;
const SPINE_WIDTH = 48;
const SHELVES = [352, 704, 1056];

/** Capas de frente e lombadas (geradas por scripts/brand_spines.py), na ordem de cada prateleira. */
type Item = { cover: string } | { series: string; volume: number };
const spines = (series: string, count: number): Item[] => Array.from({ length: count }, (_, i) => ({ series, volume: i + 1 }));

const ROWS: Item[][] = [
  [...spines('one-piece', 3), { cover: 'frieren' }, ...spines('frieren', 3), { cover: 'apothecary-diaries' }, ...spines('apothecary-diaries', 3), { cover: 'naruto' }, ...spines('naruto', 3), { cover: 'chainsaw-man' }, ...spines('chainsaw-man', 2), { cover: 'yuru-camp' }, ...spines('yuru-camp', 2)],
  [{ cover: 'kagurabachi' }, ...spines('kagurabachi', 3), { cover: 'demon-slayer' }, ...spines('demon-slayer', 4), { cover: 'jujutsu-kaisen' }, ...spines('jujutsu-kaisen', 3), { cover: 'historie' }, ...spines('historie', 3), { cover: 'chihayafuru' }, ...spines('chihayafuru', 3)],
  [...spines('spy-x-family', 4), { cover: 'spy-x-family' }, ...spines('attack-on-titan', 3), { cover: 'attack-on-titan' }, ...spines('dragon-ball', 4), { cover: 'dragon-ball' }, ...spines('baki', 3), { cover: 'baki' }, ...spines('iruma-kun', 2), { cover: 'iruma-kun' }],
];

const Volume: React.FC<{ item: Item; files: string[] }> = ({ item, files }) => {
  const shadow = '6px 4px 16px rgba(0,0,0,.6)';
  if ('cover' in item) {
    const file = files.find((name) => name.startsWith(`${item.cover}.`));
    if (!file) return <div style={{ width: 210, height: VOLUME_HEIGHT, background: BRAND.graphite, flexShrink: 0 }} />;
    return <Img src={staticFile(`covers/${file}`)} style={{ height: VOLUME_HEIGHT, width: 'auto', flexShrink: 0, borderRadius: 3, boxShadow: shadow }} />;
  }
  if (files.length === 0) return <div style={{ width: SPINE_WIDTH, height: VOLUME_HEIGHT, background: BRAND.graphite, flexShrink: 0 }} />;
  return <Img src={staticFile(`covers/lombadas/${item.series}-${item.volume}.png`)} style={{ height: VOLUME_HEIGHT - 4, width: SPINE_WIDTH, flexShrink: 0, borderRadius: 3, boxShadow: shadow }} />;
};

const Shelf: React.FC<{ y: number }> = ({ y }) => (
  <>
    <div style={{ position: 'absolute', left: -300, width: 2520, top: y - 338, height: 338, background: 'linear-gradient(180deg, rgba(0,0,0,.75), rgba(0,0,0,0) 40%), #1B1215' }} />
    <div style={{ position: 'absolute', left: -300, width: 2520, top: y, height: 14, background: BRAND.red }} />
    <div style={{ position: 'absolute', left: -300, width: 2520, top: y + 14, height: 26, background: `linear-gradient(${BRAND.redDark}, #4A0410)`, boxShadow: '0 18px 30px rgba(0,0,0,.6)' }} />
  </>
);

/** A estante se enchendo, usada na intro e, escurecida, no fundo da tela final. */
export const ShelfWall: React.FC<{ covers: string[] }> = ({ covers }) => {
  const frame = useCurrentFrame();
  return (
    <>
      {SHELVES.map((y) => <Shelf key={y} y={y} />)}
      {ROWS.map((row, shelf) => (
        <div key={SHELVES[shelf]} style={{ position: 'absolute', left: 0, width: 1920, top: SHELVES[shelf] - VOLUME_HEIGHT, height: VOLUME_HEIGHT, display: 'flex', justifyContent: 'center', alignItems: 'flex-end', gap: 2 }}>
          {row.map((item, i) => {
            // Cada volume leva 18 quadros para pousar; o próximo começa 3 quadros depois.
            const start = -6 + i * 3 + shelf * 6;
            const progress = interpolate(frame, [start, start + 18], [0, 1], arrive);
            return (
              <div key={'cover' in item ? item.cover : `${item.series}-${item.volume}`} style={{ display: 'flex', opacity: Math.min(1, progress * 2), transform: `translate(${(1 - progress) * 150}px, ${(1 - progress) * -90}px) rotate(${(1 - progress) * 9}deg)` }}>
                <Volume item={item} files={covers} />
              </div>
            );
          })}
        </div>
      ))}
    </>
  );
};

/** As capas não são versionadas: `npm run brand` copia de <mediaRoot>/_marca/capas e passa os nomes. */
export const ChannelIntro: React.FC<{ covers: string[] }> = ({ covers }) => {
  const frame = useCurrentFrame();
  // Um único movimento de câmera, sem cortes nem tremor.
  const zoom = interpolate(frame, [0, LOGO_AT], [1.32, 1], smooth) + interpolate(frame, [LOGO_AT, 150], [0, 0.05], clamp);
  const pan = interpolate(frame, [0, LOGO_AT], [150, 0], smooth);
  const dim = interpolate(frame, [LOGO_AT - 6, LOGO_AT + 16], [0, 0.86], smooth);
  const logo = interpolate(frame, [LOGO_AT - 4, LOGO_AT + 20], [0, 1], arrive);
  const tagline = interpolate(frame, [LOGO_AT + 16, LOGO_AT + 34], [0, 1], arrive);
  const fadeOut = interpolate(frame, [140, 149], [0, 1], smooth);

  return (
    <AbsoluteFill style={{ background: '#0E090B', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translateX(${pan}px) scale(${zoom})` }}>
        <ShelfWall covers={covers} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: BRAND.black, opacity: dim }} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 44%, ${BRAND.redDark}77, transparent 52%)`, opacity: logo }} />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', paddingBottom: 130, opacity: logo, transform: `scale(${0.82 + 0.18 * logo + interpolate(frame, [LOGO_AT, 150], [0, 0.035], clamp)})` }}>
        {frame >= LOGO_AT - 4 ? <MangaAtlasLogo size={760} t={frame - (LOGO_AT - 4)} /> : null}
      </AbsoluteFill>
      <div style={{ position: 'absolute', top: 915, width: '100%', textAlign: 'center', color: BRAND.paper, fontFamily: FONT.body, fontWeight: 900, fontSize: 36, letterSpacing: 7, opacity: tagline, transform: `translateY(${(1 - tagline) * 26}px)` }}>
        NOTÍCIAS <span style={{ color: BRAND.red }}>•</span> ANÁLISES <span style={{ color: BRAND.red }}>•</span> RECOMENDAÇÕES
      </div>
      <AbsoluteFill style={{ background: BRAND.black, opacity: fadeOut }} />
      <Audio src={staticFile('audio/brand/intro-tema.wav')} />
    </AbsoluteFill>
  );
};
