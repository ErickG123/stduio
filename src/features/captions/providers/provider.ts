import type { TranscriptDocument } from '../types/captions';

export type TranscriptionRequest = { mediaPath: string; projectId: string; language?: 'pt-BR' | 'auto' };

export interface TranscriptionProvider {
  readonly id: string;
  transcribe(request: TranscriptionRequest): Promise<TranscriptDocument>;
}
