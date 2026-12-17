import React from 'react';
import { LowerThird, type LowerThirdProps } from '../compositions/LowerThird';

export type MangaLowerThirdProps = LowerThirdProps & { work: string; volume?: string; publisher?: string };

export const MangaLowerThird: React.FC<MangaLowerThirdProps> = (props) => <LowerThird {...props} variant="colecao"/>;
