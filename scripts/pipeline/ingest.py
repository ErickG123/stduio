"""Traz a gravação horizontal para o estúdio e cria projects/<id>/edit.json.

Uso: python scripts/pipeline/ingest.py <projeto> <arquivo, pasta ou vários arquivos> [--list]

Uma pasta entra em ordem de nome (01, 02, ..., 10, ou a data que o celular põe no nome). Vários
arquivos entram na ordem escrita. --list mostra ordem, tempos e avisos sem copiar nada.
Os arquivos de origem são somente lidos. A cópia só vale quando o SHA-256 é igual ao da origem.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import common as c
import voice

BLOCK = 8 * 1024 * 1024
EXTENSIONS = ('.mp4', '.mov', '.m4v', '.mkv')
W, H = 1920, 1080
VIDEO = c.H264_MASTER  # esta cópia ainda será recodificada no render


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as file:
        while block := file.read(BLOCK):
            digest.update(block)
    return digest.hexdigest()


def copy_verified(source, target):
    """Copia em blocos e confere lendo a cópia de novo; nunca substitui um arquivo existente."""
    partial, digest = target.with_name(target.name + '.partial'), hashlib.sha256()
    try:
        with open(source, 'rb') as reader, open(partial, 'wb') as writer:
            while block := reader.read(BLOCK):
                digest.update(block)
                writer.write(block)
        c.require(sha256(partial) == digest.hexdigest(), 'A cópia ficou diferente da gravação original. Tente de novo.')
        os.rename(partial, target)
    finally:
        partial.unlink(missing_ok=True)
    return digest.hexdigest()


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)],
                         check=True, capture_output=True, text=True, encoding='utf-8').stdout
    data = json.loads(out)
    video = next((s for s in data['streams'] if s['codec_type'] == 'video'), None)
    audio = next((s for s in data['streams'] if s['codec_type'] == 'audio'), None)
    c.require(video, 'O arquivo não tem vídeo.')
    rotation = int(next((x['rotation'] for x in video.get('side_data_list', []) if 'rotation' in x), 0))
    width, height = (video['height'], video['width']) if abs(rotation) % 180 == 90 else (video['width'], video['height'])
    video_seconds, audio_seconds = (float((s or {}).get('duration') or data['format']['duration']) for s in (video, audio))
    tags = {**data['format'].get('tags', {}), **video.get('tags', {})}
    return {'width': width, 'height': height, 'rotation': rotation, 'frameRate': video['avg_frame_rate'],
            'videoCodec': video['codec_name'], 'pixelFormat': video.get('pix_fmt'), 'colorSpace': video.get('color_space'),
            'colorTransfer': video.get('color_transfer'), 'pixelAspect': video.get('sample_aspect_ratio'),
            'audioCodec': audio and audio['codec_name'], 'sampleRate': audio and audio['sample_rate'],
            'recordedAt': tags.get('creation_time'), 'videoSeconds': video_seconds,
            'durationSeconds': int((min(video_seconds, audio_seconds) if audio else video_seconds) * 1000) / 1000}


def natural(path):
    """Ordem de nome em que 2 vem antes de 10."""
    return [(0, int(x), '') if x.isdigit() else (1, 0, x) for x in re.split(r'(\d+)', path.stem.casefold()) if x]


def find_clips(sources):
    paths = [Path(s) for s in sources]
    if len(paths) == 1 and paths[0].is_dir():
        paths = sorted((p for p in paths[0].iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS), key=natural)
        c.require(paths, f'Nenhum vídeo em {sources[0]}. Formatos aceitos: {", ".join(EXTENSIONS)}.')
    for path in paths:
        c.require(path.is_file(), f'Gravação não encontrada: {path}')
        c.require(path.suffix.lower() in EXTENSIONS, f'Formato não suportado: {path.name}')
    c.require(len({p.resolve() for p in paths}) == len(paths), 'O mesmo arquivo aparece duas vezes.')
    return paths


def is_hdr(info):
    return info['colorTransfer'] in ('smpte2084', 'arib-std-b67')


def warnings(info):
    found = []
    if info['width'] < info['height']:
        found.append('gravado em pé: entra inteiro, com faixas escuras dos lados')
    elif info['width'] * 9 != info['height'] * 16:
        found.append('fora de 16:9: entra inteiro, com faixas escuras')
    if min(info['width'], info['height']) < H:
        found.append(f'resolução menor ({info["width"]}x{info["height"]}): pode ficar menos nítido')
    if not info['audioCodec']:
        found.append('sem áudio: entra com silêncio')
    elif info['videoSeconds'] - info['durationSeconds'] > .5:
        found.append('o áudio termina antes do vídeo')
    if is_hdr(info):
        found.append('HDR: não entra na junção')
    return found


def plan(paths):
    """Mede cada clipe e calcula onde ele começa no vídeo juntado."""
    clips, frame = [], 0
    for path in paths:
        info = probe(path)
        frames = int(info['videoSeconds'] * c.FPS + 1e-3)
        c.require(frames > 0, f'{path.name}: vídeo vazio.')
        c.require(info['pixelAspect'] in (None, '0:1', '1:1'), f'{path.name}: pixels não quadrados; converta antes.')
        clips.append({'file': path.name, 'startSeconds': frame / c.FPS, 'endSeconds': (frame + frames) / c.FPS,
                      'frames': frames, 'warnings': warnings(info), **info})
        frame += frames
    for i, clip in enumerate(clips, 1):
        minutes, seconds = divmod(clip['startSeconds'], 60)
        rate = frames_per_second(clip['frameRate'])
        print(f'{i:3}. {int(minutes):02}:{seconds:05.2f}  {clip["file"]}  {clip["videoSeconds"]:.1f} s, '
              f'{clip["width"]}x{clip["height"]}, {rate:.4g} quadros/s')
        for text in clip['warnings']:
            print(f'       ATENÇÃO: {text}')
    times = [x['recordedAt'] for x in clips]
    if all(times) and times != sorted(times):
        print('ATENÇÃO: a ordem acima não é a de gravação. Se estiver errada, renomeie com 01, 02, 03 ou liste os arquivos na ordem.')
    print(f'Total: {frame / c.FPS / 60:.1f} min em {len(clips)} clipe(s)')
    return clips


def frames_per_second(value):
    top, _, bottom = value.partition('/')
    return int(top) / int(bottom or 1) if int(bottom or 1) else 0


def normalize(runner, source, clip, work, label):
    """Deixa o clipe em 1920x1080, 30 quadros/s e 48 kHz, sem esticar; o ffmpeg já aplica a rotação do celular."""
    key = hashlib.sha256(json.dumps([clip['sha256'], clip['frames'], VIDEO]).encode()).hexdigest()[:20]
    video, audio = work / f'clip-{key}.mp4', work / f'clip-{key}.wav'
    seconds = clip['frames'] / c.FPS
    if not video.exists():
        # Sem etiqueta de cor, HD é BT.709; o padrão do ffmpeg seria BT.601 e mudaria as cores.
        matrix = '' if clip['colorSpace'] not in (None, 'unknown') else 'in_color_matrix=bt709:'
        graph = (f'fps={c.FPS}:start_time=0,scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2:'
                 f'flags=lanczos:{matrix}out_color_matrix=bt709:out_range=tv,format=yuv420p,'
                 f'pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0F1012,tpad=stop_mode=clone:stop_duration=1,{c.COLOR}')
        partial = video.with_name(video.stem + '.partial.mp4')
        c.run(runner, c.FFMPEG + ['-i', source, '-map', '0:v:0', '-an', '-vf', graph, '-frames:v', clip['frames'],
                                  *VIDEO, partial], f'{label}: imagem')
        os.replace(partial, video)
    if not audio.exists():
        partial = audio.with_name(audio.stem + '.partial.wav')
        origin = (['-i', source, '-map', '0:a:0'] if clip['audioCodec'] else ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo'])
        # first_pts=0 mantém o atraso real entre som e imagem de cada clipe.
        filters = f'aresample=48000:async=1:first_pts=0,apad=whole_dur={seconds:.6f},atrim=duration={seconds:.6f}'
        c.run(runner, c.FFMPEG + origin + ['-vn', '-af', filters, '-t', f'{seconds:.6f}', '-c:a', 'pcm_s16le',
                                           '-ar', '48000', '-ac', '2', partial], f'{label}: som')
        os.replace(partial, audio)
    return video, audio


def even_clips(runner, clips, wavs, work):
    """Iguala a fala entre clipes com um ganho fixo por clipe. O tratamento da voz acontece depois, na edição."""
    infos = []
    for wav in wavs:
        mono = work / 'analise.wav'
        c.extract_wav(runner, wav, mono)
        infos.append(voice.analyze(mono))
        mono.unlink()
    result = []
    for clip, wav, gain in zip(clips, wavs, voice.even_gains(infos)):
        clip['gainDb'] = gain
        if abs(gain) < 1:
            result.append(wav)
            continue
        target = wav.with_name(wav.stem + '-igual.wav')
        c.run(runner, c.FFMPEG + ['-i', wav, '-af', f'volume={gain}dB,alimiter=limit=0.89:level=0:latency=1', '-c:a', 'pcm_s16le', target], 'igualar volume')
        print(f'  {clip["file"]}: volume da fala {gain:+.1f} dB, para igualar aos outros')
        result.append(target)
    return result


def measure_voice(project, source):
    """Mede a gravação ao entrar no projeto e avisa quando ela está baixa demais."""
    runner, mono = c.make_runner(c.PROJECTS / project / 'qa/logs'), source.with_name('analise.wav')
    c.extract_wav(runner, source, mono)
    info, loudness = voice.analyze(mono), c.measure_loudness(runner, source)
    mono.unlink()
    if info['level'] is None:
        print('ATENÇÃO: não encontrei fala na gravação.')
        return {'loudness': loudness, 'speechSeconds': info['speechSeconds']}
    print(f'Voz: {loudness["integratedLufs"]:.1f} LUFS, {len(info["quiet"])} trecho(s) em que ela baixa; o tratamento leva a voz a {voice.STANDARD["targetLufs"]} LUFS.')
    if loudness['integratedLufs'] < voice.LOW_SOURCE:
        print('ATENÇÃO: gravação baixa demais; o som da sala pode aparecer. Ouça voz-depois.wav antes do render.')
    return {'loudness': loudness, 'noiseDb': info['noise'] and round(info['noise'], 1), 'spreadDb': info['spreadDb'], 'toneDb': info['toneDb'], 'quiet': info['quiet']}


def join_clips(sources, clips, folder, target):
    """Copia os originais, uniformiza um clipe por vez e junta. Se parar no meio, repetir o comando continua."""
    c.require(not any(map(is_hdr, clips)), 'Há clipe em HDR. Grave com HDR desligado ou traga esse clipe convertido.')
    seconds = clips[-1]['endSeconds']
    size = sum(p.stat().st_size for p in sources)
    c.require_free_disk(folder, (size + 2 * seconds * 45e6 / 8) / 1024 ** 3 + 5)
    originals, work = folder / 'originais', folder / 'work' / 'ingest'
    originals.mkdir(exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    for i, (source, clip) in enumerate(zip(sources, clips), 1):
        copy = originals / f'{i:02}-{source.name}'
        print(f'copiando {i}/{len(clips)}: {source.name}', flush=True)
        if copy.exists():
            clip['sha256'] = sha256(source)
            c.require(sha256(copy) == clip['sha256'], f'{copy} já existe com outro conteúdo. A ordem ou a lista de clipes mudou.')
        else:
            clip['sha256'] = copy_verified(source, copy)
        clip['copy'] = str(copy)
    runner = c.make_runner(work / 'logs')
    parts = [normalize(runner, x['copy'], x, work, f'clipe {i}/{len(clips)}') for i, x in enumerate(clips, 1)]
    video, audio, partial = work / 'joined.mp4', work / 'joined.wav', work / 'joined.partial.mov'
    c.join_videos(runner, [v for v, _ in parts], work / 'video.txt', video)
    evened = even_clips(runner, clips, [a for _, a in parts], work)
    c.write_concat(work / 'audio.txt', evened)
    c.run(runner, c.FFMPEG + ['-f', 'concat', '-safe', '0', '-i', work / 'audio.txt', '-c', 'copy', '-rf64', 'auto', audio], 'juntar som')
    c.run(runner, c.FFMPEG + ['-i', video, '-i', audio, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', partial], 'montar gravação')
    out, _ = runner.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,nb_frames,duration', '-of', 'json', str(partial)], 'conferir')
    streams = {s['codec_type']: s for s in c.read_json(out)['streams']}
    c.require(int(streams['video']['nb_frames']) == sum(x['frames'] for x in clips)
              and all(abs(float(s['duration']) - seconds) < .02 for s in streams.values()), 'A junção ficou com duração errada.')
    os.rename(partial, target)
    for path in {video, audio, *evened, *(p for pair in parts for p in pair)}:
        path.unlink()
    return c.resources(runner)


def ingest(project, sources, only_list=False):
    c.require(re.fullmatch(r'MA-\d{8}-[A-Z0-9][A-Z0-9-]{1,48}', project), 'Use um ID como MA-AAAAMMDD-TEMA, em maiúsculas.')
    sources = find_clips(sources)
    clips = plan(sources)
    joined, info = len(clips) > 1, clips[0]
    if not joined:
        c.require(info['audioCodec'], 'O arquivo não tem áudio.')
        c.require(info['width'] * 9 == info['height'] * 16,
                  f'A gravação tem {info["width"]}x{info["height"]}; o vídeo longo exige 16:9. Vertical nativo segue vertical-video-production.')
    if only_list:
        return
    root, folder = c.PROJECTS / project, c.media_root() / project
    manifest, target = root / 'edit.json', folder / f'source-original{".mov" if joined else sources[0].suffix.lower()}'
    c.require(not manifest.exists(), f'{manifest} já existe.')
    c.require(not target.exists(), f'{target} já existe.')
    folder.mkdir(parents=True, exist_ok=True)
    if joined:
        used = join_clips(sources, clips, folder, target)
        report = {'copy': str(target), 'sha256': sha256(target), 'joined': True, **probe(target), 'resources': used, 'clips': clips}
    else:
        size = sources[0].stat().st_size / 1024 ** 3
        c.require_free_disk(folder, size + 10)
        print(f'copiando {size:.1f} GiB e conferindo', flush=True)
        report = {'original': str(sources[0]), 'copy': str(target), 'sha256': copy_verified(sources[0], target), **info}
        if is_hdr(info):
            print('ATENÇÃO: gravação em HDR; as cores precisam de teste antes do render.')
    (root / 'assets').mkdir(parents=True, exist_ok=True)
    report['voice'] = measure_voice(project, target)
    c.write_json(root / 'source-report.json', report)
    c.write_json(manifest, {
        'schemaVersion': 1, 'source': f'{project}/{target.name}', 'sourceDuration': report['durationSeconds'],
        'output': project, 'version': 1, 'audio': voice.STANDARD, 'intro': True, 'endScreen': True,
        'cuts': [], 'insertions': [], 'notes': [], 'corrections': [], 'chapters': [], 'publishing': {}})
    print(f'Pronto: {manifest}. Próximo passo: npm run long -- {project} transcribe')


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    parser.add_argument('source', nargs='+')
    parser.add_argument('--list', action='store_true', help='só mostra a ordem e os avisos')
    args = parser.parse_args()
    ingest(args.project, args.source, args.list)


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError, MemoryError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f'ERRO: {error}')
