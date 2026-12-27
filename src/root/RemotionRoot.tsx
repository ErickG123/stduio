import React from 'react';
import { Composition, Folder } from 'remotion';
import { Intro } from '../compositions/Intro';
import { EndScreen } from '../compositions/EndScreen';
import { LowerThird } from '../compositions/LowerThird';
import { UnboxingDemo } from '../compositions/UnboxingDemo';
import { ShortDemo } from '../compositions/ShortDemo';
import { CHANNEL_INTRO_FRAMES, ChannelIntro } from '../compositions/ChannelIntro';
import { CHANNEL_END_SCREEN_FRAMES, ChannelEndScreen } from '../compositions/ChannelEndScreen';
import { SHORT_CLOSING_FRAMES, ShortClosing } from '../compositions/ShortClosing';
import { MangaAtlasLogo } from '../components/MangaAtlasLogo';
import { FPS } from '../theme/tokens';
import { project001 } from '../data/project001';
import { DerivedShort9x16 } from '../features/vertical/components/DerivedShort9x16';
import { NativeVertical9x16 } from '../features/vertical/components/NativeVertical9x16';
import { derivedShortDemo, nativeVerticalDemo } from '../features/vertical/data/demoManifests';
import { derivedFrameDurations } from '../features/vertical/utils/derived-layout.mjs';
import { MangaCaptionDemo9x16, MangaChapterTransitionDemo, MangaCollectionShowcaseDemo, MangaEditorialCardDemo, MangaTitleCardDemo } from '../compositions/BrandKitDemo';

const UNBOXING_FRAMES=project001.reduce((sum,x)=>sum+x.durationFrames,0);
const LogoStill: React.FC = () => <MangaAtlasLogo size={2400}/>;
export const RemotionRoot: React.FC = () => <>
  <Folder name="Identidade">
    <Composition id="ChannelLogo" component={LogoStill} durationInFrames={1} fps={FPS} width={2400} height={2400}/>
    <Composition id="ChannelIntro16x9" component={ChannelIntro} defaultProps={{covers:[] as string[]}} durationInFrames={CHANNEL_INTRO_FRAMES} fps={FPS} width={1920} height={1080}/>
    <Composition id="ShortClosing9x16" component={ShortClosing} defaultProps={{covers:[] as string[]}} durationInFrames={SHORT_CLOSING_FRAMES} fps={FPS} width={1080} height={1920}/>
    <Composition id="ChannelEndScreen16x9" component={ChannelEndScreen} defaultProps={{covers:[] as string[]}} durationInFrames={CHANNEL_END_SCREEN_FRAMES} fps={FPS} width={1920} height={1080}/>
    <Composition id="IntroMain16x9" component={Intro} durationInFrames={108} fps={FPS} width={1920} height={1080}/>
    <Composition id="IntroMain9x16" component={Intro} defaultProps={{vertical:true}} durationInFrames={108} fps={FPS} width={1080} height={1920}/>
    <Composition id="IntroMain16x9Clean" component={Intro} defaultProps={{artDirection:'clean'}} durationInFrames={108} fps={FPS} width={1920} height={1080}/>
    <Composition id="IntroBumper9x16" component={Intro} defaultProps={{vertical:true,bumper:true}} durationInFrames={30} fps={FPS} width={1080} height={1920}/>
    <Composition id="IntroBumper16x9" component={Intro} defaultProps={{bumper:true}} durationInFrames={30} fps={FPS} width={1920} height={1080}/>
    <Composition id="EndScreen16x9" component={EndScreen} durationInFrames={450} fps={FPS} width={1920} height={1080}/>
    <Composition id="EndScreen9x16" component={EndScreen} defaultProps={{vertical:true}} durationInFrames={450} fps={FPS} width={1080} height={1920}/>
    <Composition id="EndScreenDynamic16x9" component={EndScreen} defaultProps={{artDirection:'dynamic'}} durationInFrames={450} fps={FPS} width={1920} height={1080}/>
  </Folder>
  <Folder name="Templates">
    <Composition id="DerivedShort9x16" component={DerivedShort9x16} defaultProps={{manifest:derivedShortDemo}} durationInFrames={450} fps={FPS} width={1080} height={1920}
      calculateMetadata={({props}) => ({durationInFrames:derivedFrameDurations(props.manifest,FPS).durationInFrames})}/>
    <Composition id="NativeVertical9x16" component={NativeVertical9x16} defaultProps={{manifest:nativeVerticalDemo}} durationInFrames={450} fps={FPS} width={1080} height={1920}
      calculateMetadata={({props}) => ({durationInFrames:Math.max(1,Math.ceil(props.manifest.durationMs*FPS/1000))})}/>
    <Composition id="UnboxingDemo16x9" component={UnboxingDemo} durationInFrames={UNBOXING_FRAMES} fps={FPS} width={1920} height={1080}/>
    <Composition id="UnboxingDemo9x16" component={UnboxingDemo} defaultProps={{vertical:true}} durationInFrames={UNBOXING_FRAMES} fps={FPS} width={1080} height={1920}/>
    <Composition id="UnboxingNews16x9" component={UnboxingDemo} defaultProps={{variant:'news'}} durationInFrames={UNBOXING_FRAMES} fps={FPS} width={1920} height={1080}/>
    <Composition id="UnboxingShorts9x16" component={UnboxingDemo} defaultProps={{vertical:true,variant:'shorts'}} durationInFrames={UNBOXING_FRAMES} fps={FPS} width={1080} height={1920}/>
    <Composition id="ShortDemo9x16" component={ShortDemo} durationInFrames={450} fps={FPS} width={1080} height={1920}/>
    <Composition id="LowerThird16x9" component={LowerThird} defaultProps={{title:'YURU CAMP — VOLUMES 17–19',work:'MANGÁ ATLAS',volume:'VOL. 17–19'}} durationInFrames={120} fps={FPS} width={1920} height={1080}/>
    <Composition id="MangaTitleCard16x9" component={MangaTitleCardDemo} durationInFrames={90} fps={FPS} width={1920} height={1080}/>
    <Composition id="MangaEditorialCard16x9" component={MangaEditorialCardDemo} durationInFrames={90} fps={FPS} width={1920} height={1080}/>
    <Composition id="MangaCollectionShowcase16x9" component={MangaCollectionShowcaseDemo} durationInFrames={90} fps={FPS} width={1920} height={1080}/>
    <Composition id="MangaChapterTransition16x9" component={MangaChapterTransitionDemo} durationInFrames={45} fps={FPS} width={1920} height={1080}/>
    <Composition id="MangaCaptionDemo9x16" component={MangaCaptionDemo9x16} durationInFrames={135} fps={FPS} width={1080} height={1920}/>
  </Folder>
</>;
