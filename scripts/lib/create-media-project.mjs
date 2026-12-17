import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { basename, dirname, extname, join, parse, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { rankCandidates } from '../../src/features/clip-extraction/utils/rank-candidates.mjs';
import { chooseSafeCropMode } from '../../src/features/vertical/utils/crop.mjs';
import { inferCaptionFormat, importCaptionFile, readRawTranscript, reviewedTranscriptSegments, saveCaptionSet, saveJson, wordCaptionsFromSegments } from './transcript.mjs';
import { detectSceneChanges, inspectAudio, probeMedia, runLocalWhisper, validateDecode } from './media-analysis.mjs';

const VIDEO_EXTENSIONS = new Set(['.mp4', '.mov', '.m4v']);
const platforms = ['youtube-shorts', 'instagram-reels', 'tiktok'];

function sha256(path) { return createHash('sha256').update(readFileSync(path)).digest('hex'); }
function safeProjectId(id) { return /^[a-z0-9][a-z0-9_-]{1,63}$/i.test(id); }

function parseArgs(args) {
  const options = {};
  for (let index = 0; index < args.length; index++) {
    const arg = args[index];
    if (arg.startsWith('--')) {
      const [key, inline] = arg.slice(2).split('=', 2);
      options[key] = inline ?? args[++index];
    }
  }
  return options;
}

function copySource(input, footageDir) {
  const source = resolve(input);
  if (!existsSync(source)) throw new Error(`Source media does not exist: ${source}`);
  const extension = extname(source).toLowerCase();
  if (!VIDEO_EXTENSIONS.has(extension)) throw new Error(`Only MP4/MOV media is supported: ${extension}`);
  const hash = sha256(source);
  const originalName = basename(source);
  let target = join(footageDir, originalName);
  if (existsSync(target) && sha256(target) !== hash) target = join(footageDir, `${parse(originalName).name}-${hash.slice(0, 8)}${extension}`);
  if (!existsSync(target)) copyFileSync(source, target, 1);
  if (sha256(target) !== hash) throw new Error('Copied source hash does not match input.');
  return { absolutePath: target, file: basename(target), sha256: hash, bytes: statSync(target).size, publicPath: `footage/${basename(footageDir)}/${basename(target)}` };
}

function loadTranscript(options, projectPaths, mediaPath, durationMs) {
  let rawTranscript;
  let providerStatus;
  if (options.transcript) {
    const input = resolve(options.transcript);
    const format = inferCaptionFormat(input);
    rawTranscript = format === 'json' ? readRawTranscript(input) : importCaptionFile(input, format);
    providerStatus = format === 'json' ? (rawTranscript.provider ?? 'imported-json') : `imported-${format}`;
    if (format !== 'json') copyFileSync(input, join(projectPaths.captions, `transcript.raw.${format}`));
  } else {
    const prefix = join(projectPaths.output, 'captions', 'transcript.raw');
    mkdirSync(dirname(prefix), { recursive: true });
    const result = runLocalWhisper({ mediaPath, outputPrefix: prefix, modelPath: process.env.MA_WHISPER_MODEL, language: 'pt' });
    providerStatus = result.status;
    if (result.status === 'completed') {
      const whisperRaw = readRawTranscript(result.rawJsonPath);
      rawTranscript = { schemaVersion: 1, language: 'pt-BR', provider: 'whisper.cpp', sourceFile: basename(mediaPath), segments: reviewedTranscriptSegments((awaitImportWhisper(whisperRaw))), reviewRequired: [] };
    }
  }
  if (!rawTranscript) return { segments: [], providerStatus, wordTimingsAvailable: false };
  const rawSegments = rawTranscript.segments ?? [];
  const reviewed = reviewedTranscriptSegments(rawSegments);
  const source = rawTranscript.provider === 'whisper.cpp' ? 'whisper.cpp' : 'imported';
  const reviewRequired = reviewed.filter((segment) => segment.reviewRequired).map((segment) => ({ startMs: segment.startMs, endMs: segment.endMs, text: segment.text, reason: 'ASR confidence below 0.62; editorial review required.' }));
  const document = { schemaVersion: 1, language: rawTranscript.language ?? 'pt-BR', provider: source, sourceFile: rawTranscript.sourceFile ?? basename(mediaPath), segments: reviewed, reviewRequired };
  saveJson(join(projectPaths.captions, 'transcript.reviewed.json'), document);
  const allSegments = reviewed.filter((segment) => segment.startMs < durationMs && segment.endMs <= durationMs);
  const captionSet = saveCaptionSet(projectPaths.captions, allSegments);
  return { segments: allSegments, providerStatus, wordTimingsAvailable: captionSet.wordTimingsAvailable, reviewRequired };
}

// Keep the Whisper JSON adapter in the provider module to share the same parser as tests/CLI.
function awaitImportWhisper(raw) {
  const list = raw.transcription ?? raw.segments ?? raw.results ?? [];
  const time = (value) => {
    if (typeof value === 'number') return value * 1000;
    const match = String(value ?? '').match(/(?:(\d+):)?(\d{2}):(\d{2})[,.](\d{1,3})/);
    return match ? (((Number(match[1] ?? 0) * 60 + Number(match[2])) * 60 + Number(match[3])) * 1000) + Number(match[4].padEnd(3, '0')) : null;
  };
  return list.map((segment) => {
    const tokens = (segment.tokens ?? []).filter((token) => !token.special && token.text?.trim());
    const words = tokens.map((token) => ({ text: token.text, startMs: time(token.timestamps?.from), endMs: time(token.timestamps?.to), confidence: token.p ?? token.probability ?? null })).filter((word) => word.startMs !== null && word.endMs !== null);
    const confidence = words.length ? words.reduce((sum, word) => sum + (word.confidence ?? 0), 0) / words.length : null;
    return { text: String(segment.text ?? tokens.map((token) => token.text).join('')).trim(), startMs: time(segment.timestamps?.from ?? segment.start), endMs: time(segment.timestamps?.to ?? segment.end), confidence, ...(words.length ? { words } : {}) };
  }).filter((segment) => segment.text && segment.startMs !== null && segment.endMs !== null && segment.endMs > segment.startMs);
}

export async function createMediaProject(args, origin) {
  const options = parseArgs(args);
  if (!safeProjectId(options.project) || !options.input) throw new Error(`Usage: --project <id> --input <file> [--transcript <srt|vtt|json>]`);
  const projectId = options.project;
  const projectRoot = resolve('projects', projectId);
  const footageDir = resolve('public/footage', projectId);
  const outputDir = resolve('out', projectId);
  const projectPaths = {
    projectRoot,
    sources: join(projectRoot, 'sources'),
    raw: join(projectRoot, 'raw'),
    captions: join(projectRoot, 'captions'),
    clips: join(projectRoot, 'clips'),
    renders: join(projectRoot, 'renders'),
    output: outputDir,
    qa: join(outputDir, 'qa'),
  };
  Object.values(projectPaths).forEach((path) => mkdirSync(path, { recursive: true }));
  mkdirSync(footageDir, { recursive: true });
  const source = copySource(options.input, footageDir);
  const media = probeMedia(source.absolutePath);
  const decoded = validateDecode(source.absolutePath);
  if (!decoded.passed) throw new Error(`Source decode check failed; original preserved: ${decoded.error}`);
  const isPortrait = media.video.height > media.video.width;
  const aspectCorrect = origin === 'native' ? isPortrait : media.video.width > media.video.height;
  const audio = inspectAudio(source.absolutePath, media.audioStreams > 0);
  const scenes = detectSceneChanges(source.absolutePath);
  const transcript = loadTranscript(options, projectPaths, source.absolutePath, media.durationSeconds * 1000);
  const sourceId = `src-${source.sha256.slice(0, 10)}`;
  const parentVideoId = origin === 'derived' ? (options['parent-id'] || sourceId) : null;
  const project = {
    schemaVersion: 1,
    id: projectId,
    type: origin === 'derived' ? 'derived-shorts' : 'native-vertical',
    author: 'Mangá Atlas',
    publishable: false,
    status: transcript.segments.length ? 'awaiting-editorial-approval' : 'awaiting-transcript',
    source: { id: sourceId, path: source.publicPath, file: source.file, sha256: source.sha256, bytes: source.bytes, origin, parentVideoId, metadata: media, aspectValidationPassed: aspectCorrect },
    transcription: { provider: transcript.providerStatus, localByDefault: true, wordTimingsAvailable: transcript.wordTimingsAvailable, reviewRequiredCount: transcript.reviewRequired?.length ?? 0 },
    analysis: { decodePassed: decoded.passed, audio, sceneChanges: scenes, realVideoReviewed: false },
    createdAt: new Date().toISOString(),
  };
  saveJson(join(projectPaths.sources, 'video-project.json'), project);
  saveJson(join(footageDir, 'ingest-report.json'), { projectId, importedAt: project.createdAt, files: [{ file: source.file, durationSeconds: media.durationSeconds, ...media }] });
  saveJson(join(projectPaths.raw, 'source-reference.json'), { sourceId, file: source.file, relativePath: source.publicPath, sha256: source.sha256, note: 'Source was copied; original was not modified.' });

  const makeSheet = spawnSync(process.execPath, ['scripts/make-contact-sheets.mjs', '--project', projectId, '--output', `out/${projectId}/qa/contact-sheets`], { encoding: 'utf8' });
  if (makeSheet.status !== 0) project.analysis.contactSheet = { status: 'failed', detail: makeSheet.stderr?.trim() || makeSheet.error?.message };
  else project.analysis.contactSheet = { status: 'generated', path: `out/${projectId}/qa/contact-sheets/${parse(source.file).name}-contact.jpg` };

  const projectStatus = { id: projectId, status: project.status, origin, sourceId, parentVideoId, approved: false, transcriptionStatus: transcript.providerStatus, analysisStatus: 'complete-needs-visual-review', renderStatus: 'not-rendered', publishStatus: 'not-published', notes: [!media.audioStreams ? 'Audio stream missing.' : null, !aspectCorrect ? `Unexpected source aspect for ${origin} workflow.` : null, transcript.segments.length ? null : 'No transcript available; import captions or configure MA_WHISPER_MODEL.'].filter(Boolean) };
  saveJson(join(projectRoot, 'status.json'), projectStatus);

  if (transcript.segments.length) {
    if (origin === 'derived') {
      const candidates = rankCandidates(transcript.segments, { minSeconds: 12, maxSeconds: 45, limit: 6 });
      const candidateReports = [];
      for (const [index, candidate] of candidates.entries()) {
        const clipId = `clip-${String(index + 1).padStart(2, '0')}`;
        const rangeCaptions = wordCaptionsFromSegments(transcript.segments.filter((segment) => segment.startMs >= candidate.startMs && segment.endMs <= candidate.endMs)).cues;
        const decision = chooseSafeCropMode({ requested: 'crop-dynamic', hasReviewedFocus: false, subjectBox: null, captionBox: { x: 0.08, y: 0.72, width: 0.84, height: 0.12 }, sourceIsPortrait: false });
        const manifest = {
          schemaVersion: 1, id: clipId, title: candidate.text.slice(0, 72), origin: 'derived',
          source: { projectId, path: source.publicPath, parentVideoId, sourceInMs: candidate.startMs, sourceOutMs: candidate.endMs, durationMs: candidate.durationMs, durationSeconds: candidate.durationMs / 1000, fps: media.video.fps, width: media.video.width, height: media.video.height, aspectRatio: media.video.width / media.video.height },
          editorial: { hook: candidate.text.split(/[.!?]/)[0].slice(0, 100), transcriptText: candidate.text, rationale: candidate.reason, confidence: candidate.score, contextDependencies: candidate.contextDependencies, signals: candidate.signals, status: 'proposed', reviewedBy: null, reviewedAt: null },
          crop: { mode: decision.mode, decisionReason: decision.reason, keyframes: [{ frame: 0, x: 50, y: 50, source: 'auto-center', confidence: null }], subjectBox: null },
          captions: { cues: rangeCaptions.map((cue) => ({ ...cue, startMs: cue.startMs - candidate.startMs, endMs: cue.endMs - candidate.startMs, timestampMs: cue.timestampMs === null ? null : cue.timestampMs - candidate.startMs })), wordTimingsAvailable: transcript.wordTimingsAvailable, preset: 'shorts' },
          platform: Object.fromEntries(platforms.map((platform) => [platform, { title: candidate.text.slice(0, 90), description: candidate.text, hashtags: ['MangaAtlas'], cta: 'Assista ao vídeo completo no Mangá Atlas', parentVideoUrl: options['parent-url'] || null }])),
          approval: 'proposed',
        };
        const clipDir = join(projectPaths.clips, clipId);
        mkdirSync(join(clipDir, 'captions'), { recursive: true });
        saveJson(join(clipDir, 'clip-manifest.json'), manifest);
        saveCaptionSet(join(clipDir, 'captions'), manifest.captions.cues);
        candidateReports.push({ clipId, startMs: candidate.startMs, endMs: candidate.endMs, durationMs: candidate.durationMs, score: candidate.score, rationale: candidate.reason, contextDependencies: candidate.contextDependencies, approval: 'proposed', crop: decision });
      }
      saveJson(join(projectPaths.clips, 'candidates.json'), { sourceId, parentVideoId, heuristicOnly: true, candidates: candidateReports });
      projectStatus.status = candidates.length ? 'awaiting-editorial-approval' : 'no-qualified-candidates';
      projectStatus.candidateCount = candidates.length;
      saveJson(join(projectRoot, 'status.json'), projectStatus);
    } else {
      const captionData = wordCaptionsFromSegments(transcript.segments);
      const nativeManifest = { schemaVersion: 1, id: projectId, origin: 'native', sourcePath: source.publicPath, durationMs: media.durationSeconds * 1000, fps: media.video.fps, width: media.video.width, height: media.video.height, preset: options.preset || 'short-unboxing', hook: options.hook || 'Revisar hook com a fala real', captions: captionData.cues, captionPreset: options['caption-preset'] || 'unboxing', wordTimingsAvailable: captionData.wordTimingsAvailable, safeAreaPlatform: options.platform || 'youtube-shorts', fullVideoCta: null, status: 'proposed-review-required', approval: 'proposed' };
      saveJson(join(projectPaths.clips, 'native-vertical-manifest.json'), nativeManifest);
    }
  }
  const qaText = `# QA — ${projectId}\n\n- Source: ${source.file} (${source.sha256})\n- Source decode: ${decoded.passed ? 'passed' : 'failed'}\n- Audio: ${audio.status}; peak ${audio.maxVolumeDb ?? 'n/a'} dB\n- Aspect validation: ${aspectCorrect ? 'passed' : 'warning'} for ${origin}\n- Scene changes from FFmpeg: ${scenes.timestampsSeconds?.length ?? 0} (signals only; review contact sheet)\n- Transcription: ${transcript.providerStatus}; word timings ${transcript.wordTimingsAvailable ? 'available' : 'unavailable'}\n- Visual review of real footage: pending\n- Approval/publication: pending; nothing uploaded or published\n`;
  await import('node:fs/promises').then(({ writeFile }) => writeFile(join(projectRoot, 'qa.md'), qaText, 'utf8'));
  saveJson(join(projectPaths.sources, 'video-project.json'), project);
  console.log(JSON.stringify({ projectId, origin, source: source.publicPath, durationSeconds: media.durationSeconds, audio: audio.status, transcription: transcript.providerStatus, status: projectStatus.status, candidateCount: projectStatus.candidateCount ?? 0 }, null, 2));
  return { project, projectStatus, projectPaths };
}
