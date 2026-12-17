export function parseCaptionFile(content: string, format: 'srt' | 'vtt'): import('@remotion/captions').Caption[];
export function validateCaptions(captions: import('@remotion/captions').Caption[], durationMs: number, options?: { maxCharsPerLine?: number; maxLines?: number }): string[];
export function sliceCaptionsForClip(captions: import('@remotion/captions').Caption[], sourceInMs: number, sourceOutMs: number): import('@remotion/captions').Caption[];
export function applyExactGlossary(text: string, glossary: Array<{ canonical: string; aliases?: string[] }>): string;
export function exportCaptionFiles(captions: import('@remotion/captions').Caption[]): { srt: string; vtt: string };
