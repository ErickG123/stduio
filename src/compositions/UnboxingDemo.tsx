import React from 'react';
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile } from 'remotion';
import { MangaBackdrop } from '../components/MangaBackdrop';
import { TitlePlate } from '../components/TitlePlate';
import { BrandBumper } from '../components/BrandBumper';
import { BrandIntro } from '../components/BrandIntro';
import { LowerThird } from './LowerThird';
import { BRAND, BrandVariant, FONT, FPS } from '../theme/tokens';
import { project001 } from '../data/project001';
import type { Caption } from '@remotion/captions';
import { MangaAtlasCaptions } from '../features/captions/components/MangaAtlasCaptions';

export const UnboxingDemo: React.FC<{ vertical?: boolean; variant?: BrandVariant; captions?: Caption[]; captionsEnabled?: boolean }> = ({ vertical = false, variant = 'colecao', captions = [], captionsEnabled = false }) => {
  let start=0;
  return <AbsoluteFill style={{background:BRAND.black}}>
    {project001.map((shot,index) => {
      const from=start;
      start+=shot.durationFrames;
      return <Sequence from={from} durationInFrames={shot.durationFrames} key={shot.id}>
        <AbsoluteFill>
          {shot.kind === 'bumper' ? <BrandBumper vertical={vertical}/> : shot.kind === 'brand-intro' ? <BrandIntro vertical={vertical}/> : <>
            {shot.video ? <OffthreadVideo
              src={staticFile(shot.video)}
              startFrom={Math.round((shot.sourceInSeconds ?? 0) * FPS)}
              endAt={shot.sourceOutSeconds === null ? undefined : Math.round(shot.sourceOutSeconds * FPS)}
              style={{width:'100%',height:'100%',objectFit:'cover'}}
            />:<MangaBackdrop energetic={index===0} variant={variant}/>}
            <AbsoluteFill style={{display:'flex',justifyContent:'center',padding:vertical?64:120,boxSizing:'border-box'}}>
              <TitlePlate kicker={`ETAPA ${index+1} / ${project001.length}`} title={shot.label} subtitle={shot.summary} compact={vertical} variant={variant}/>
            </AbsoluteFill>
            {shot.lowerThird ? <LowerThird {...shot.lowerThird} variant={variant}/> : null}
            {!shot.video ? <div style={{position:'absolute',bottom:vertical?26:45,right:vertical?30:80,color:BRAND.paper,opacity:.7,fontFamily:FONT.body,fontSize:vertical?14:20}}>
              DEMONSTRAÇÃO DE LAYOUT — INSERIR FILMAGENS
            </div> : null}
          </>}
        </AbsoluteFill>
      </Sequence>;
    })}
    {!vertical && captionsEnabled ? <MangaAtlasCaptions captions={captions} preset="long" platform="youtube" mode="block"/> : null}
  </AbsoluteFill>;
};
