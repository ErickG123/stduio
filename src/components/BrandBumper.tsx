import React from 'react';
import { Intro } from '../compositions/Intro';

export const BrandBumper: React.FC<{ vertical?: boolean; artDirection?: 'clean' | 'dynamic' }> = ({ vertical = false, artDirection = 'dynamic' }) => (
  <Intro vertical={vertical} bumper artDirection={artDirection}/>
);
