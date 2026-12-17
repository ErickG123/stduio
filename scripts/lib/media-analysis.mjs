import { spawnSync } from 'node:child_process';

function run(command, args, options = {}) {
  const result = spawnSync(command, args, { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, ...options });
  if (result.error) throw new Error(`${command} could not start: ${result.error.message}`);
  return result;
}

export function parseFrameRate(value) {
  const [numerator, denominator] = String(value ?? '').split('/').map(Number);
  return denominator && Number.isFinite(numerator / denominator) ? numerator / denominator : Number(value) || 0;
}

export function probeMedia(path) {
  const result = run('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', path]);
  if (result.status !== 0) throw new Error(`ffprobe failed: ${result.stderr?.trim() || `exit ${result.status}`}`);
  const data = JSON.parse(result.stdout);
  const video = data.streams?.find((stream) => stream.codec_type === 'video');
  if (!video) throw new Error('No video stream found.');
  return {
    format: data.format?.format_name ?? null,
    durationSeconds: Number(data.format?.duration ?? video.duration ?? 0),
    sizeBytes: Number(data.format?.size ?? 0),
    streams: data.streams.map((stream) => ({ index: stream.index, type: stream.codec_type, codec: stream.codec_name, width: stream.width ?? null, height: stream.height ?? null, fps: stream.codec_type === 'video' ? parseFrameRate(stream.avg_frame_rate) : null, channels: stream.channels ?? null, sampleRate: stream.sample_rate ? Number(stream.sample_rate) : null })),
    video: { codec: video.codec_name, width: video.width, height: video.height, fps: parseFrameRate(video.avg_frame_rate), fpsText: video.avg_frame_rate, pixelFormat: video.pix_fmt, rotation: Number(video.tags?.rotate ?? 0) },
    audioStreams: data.streams.filter((stream) => stream.codec_type === 'audio').length,
  };
}

export function validateDecode(path) {
  const result = run('ffmpeg', ['-hide_banner', '-v', 'error', '-i', path, '-f', 'null', '-']);
  return { passed: result.status === 0, error: result.stderr?.trim() ?? '' };
}

export function inspectAudio(path, hasAudio) {
  if (!hasAudio) return { status: 'missing' };
  const result = run('ffmpeg', ['-hide_banner', '-i', path, '-vn', '-af', 'volumedetect,silencedetect=noise=-35dB:d=0.4', '-f', 'null', '-']);
  if (result.status !== 0) return { status: 'error', error: result.stderr?.trim() || `exit ${result.status}` };
  const log = result.stderr ?? '';
  const mean = log.match(/mean_volume:\s*(-?[\d.]+)\s*dB/);
  const max = log.match(/max_volume:\s*(-?[\d.]+)\s*dB/);
  const silences = [...log.matchAll(/silence_start:\s*([\d.]+)|silence_end:\s*([\d.]+)/g)].map((match) => Number(match[1] ?? match[2]));
  return { status: 'measured', meanVolumeDb: mean ? Number(mean[1]) : null, maxVolumeDb: max ? Number(max[1]) : null, silenceEventsSeconds: silences };
}

export function detectSceneChanges(path, threshold = 0.38) {
  const filter = `select='gt(scene,${threshold})',showinfo`;
  const result = run('ffmpeg', ['-hide_banner', '-i', path, '-an', '-vf', filter, '-f', 'null', '-']);
  if (result.status !== 0) return { status: 'error', error: result.stderr?.trim() || `exit ${result.status}`, timestampsSeconds: [] };
  const timestampsSeconds = [...(result.stderr ?? '').matchAll(/pts_time:([\d.]+)/g)].map((match) => Number(match[1]));
  return { status: 'measured', threshold, timestampsSeconds };
}

export function runLocalWhisper({ mediaPath, outputPrefix, modelPath, language = 'pt' }) {
  if (!modelPath) return { status: 'model-not-configured', message: 'Set MA_WHISPER_MODEL to a local whisper.cpp model path or import a transcript.' };
  const extracted = run('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-i', mediaPath, '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', `${outputPrefix}.wav`]);
  if (extracted.status !== 0) throw new Error(`Could not extract transcription audio: ${extracted.stderr?.trim()}`);
  const result = run(process.env.MA_WHISPER_BIN || 'whisper-cli', ['-m', modelPath, '-l', language, '-ojf', '-of', outputPrefix, '-f', `${outputPrefix}.wav`, '-np', '-t', String(Math.max(2, Math.min(8, Number(process.env.MA_WHISPER_THREADS) || 4)))]);
  if (result.status !== 0) throw new Error(`Local Whisper failed: ${result.stderr?.trim() || `exit ${result.status}`}`);
  return { status: 'completed', rawJsonPath: `${outputPrefix}.json`, model: modelPath, language, stdout: result.stdout, stderr: result.stderr };
}
