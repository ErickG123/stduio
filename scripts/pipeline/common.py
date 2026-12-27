"""Configuração, limites de recursos, manifestos e texto usados por shorts.py e long.py."""
import importlib.util
import json
import math
import os
import re
import shutil
import sys
import wave
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[2]
PROJECTS = WORKSPACE / 'projects'
LOGO = WORKSPACE / 'public/brand/manga-atlas-logo-circular.png'
GLOSSARY = WORKSPACE / 'src/features/captions/config/glossary.json'
CHECK_EXPORT = WORKSPACE / '.agents/skills/media-quality-assurance/scripts/check-export.py'
FONT_BOLD = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts/arialbd.ttf'

FPS = 30
MIN_FREE_PERCENT = 25
MAX_PROCESS_MIB = 1024
WHITE = (247, 246, 247, 255)
RED = (255, 41, 62, 255)
GRAY = (174, 176, 185, 255)
DARK = (15, 16, 18, 255)

FFMPEG = ['ffmpeg', '-hide_banner', '-loglevel', 'warning', '-nostdin', '-y', '-threads', '1',
          '-filter_threads', '1', '-filter_complex_threads', '1']


def h264(crf, rate):
    """Recomendação do YouTube: High Profile, CABAC, 2 quadros B e GOP fechado de meio segundo.
    Um único preset para todos os segmentos: SPS/PPS iguais permitem juntar sem recodificar."""
    return ['-c:v', 'libx264', '-preset', 'fast', '-crf', str(crf), '-profile:v', 'high', '-level:v', '4.2',
            '-threads', '1', '-bf', '2', '-b_strategy', '0', '-g', str(FPS // 2), '-keyint_min', str(FPS // 2), '-sc_threshold', '0',
            '-maxrate', f'{rate}M', '-bufsize', f'{rate}M', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-fps_mode:v', 'cfr',
            '-color_range', 'tv', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
            # Sem a segunda opção, quadros B deixam cada emenda 0,3 ms mais curta.
            '-video_track_timescale', '90000', '-movie_timescale', '90000']


# Entrega: bem acima dos 8 Mb/s sugeridos para 1080p, porque a plataforma recodifica.
MAX_MBPS = 40
H264 = h264(16, MAX_MBPS)
# Peças que ainda serão recodificadas (junção de gravações, marca): perda desprezível.
H264_MASTER = h264(10, 60)
COLOR = ('setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709,'
         'format=yuv420p')

# Imagem parada decodificada uma única vez. Com "-loop 1", o FFmpeg enfileira cópias e passa de 1,8 GiB.
STILL = f'format=rgba,loop=-1:1:0,settb=1/90000,setpts=N*{90000 // FPS}'


class ManifestError(ValueError):
    """Problema no manifesto, com mensagem para quem edita o projeto."""


def utf8_output():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')


def media_root():
    configured = os.environ.get('MA_MEDIA_ROOT')
    if not configured:
        configured = read_json(WORKSPACE / 'studio.config.json')['mediaRoot']
    return Path(configured)


def media_path(value):
    """Caminhos relativos nos manifestos partem da pasta de mídia configurada."""
    path = Path(value)
    return path if path.is_absolute() else media_root() / path


def project_dir(project):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{1,63}', project):
        raise ManifestError(f'ID de projeto inválido: {project}')
    path = PROJECTS / project
    if not path.is_dir():
        raise ManifestError(f'Projeto não encontrado: {path}')
    return path


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def make_runner(log_dir):
    """Executor que para o processo com menos de 25% de RAM livre ou acima de 1 GiB."""
    spec = importlib.util.spec_from_file_location('check_export', CHECK_EXPORT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    return module.Runner(log_dir, MIN_FREE_PERCENT, MAX_PROCESS_MIB)


def run(runner, args, label):
    print(label, flush=True)
    return runner.run([str(a) for a in args], label)


def require_free_disk(folder, gib):
    free = shutil.disk_usage(folder).free / 1024 ** 3
    if free < gib:
        raise OSError(f'{folder} tem {free:.1f} GiB livres; são necessários {gib:.1f} GiB.')


# --- Validação comum -------------------------------------------------------

def require(condition, message):
    if not condition:
        raise ManifestError(message)


def is_time(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0


def check_range(item, label):
    require(is_time(item.get('sourceIn')) and is_time(item.get('sourceOut')),
            f'{label}: sourceIn e sourceOut precisam ser segundos.')
    require(item['sourceOut'] > item['sourceIn'], f'{label}: sourceOut precisa ser maior que sourceIn.')


def check_ids(items, label):
    seen = set()
    for item in items:
        value = item.get('id')
        require(isinstance(value, str) and re.fullmatch(r'[a-z0-9][a-z0-9_-]*', value),
                f'{label}: id ausente ou inválido: {value}')
        require(value not in seen, f'{label}: id repetido: {value}')
        seen.add(value)


# --- Correções de transcrição ---------------------------------------------

def bare(token):
    return token.lower().strip(' ,.?!;:…')


def tokenize(segments):
    """Palavras do ASR em ordem, juntando partes com hífen à palavra anterior."""
    words = []
    for segment in segments:
        for word in segment['words']:
            text = (word.get('word') or word.get('text') or '').strip()
            if not text:
                continue
            if words and (text.startswith('-') or not bare(text)):
                words[-1]['text'] += text
                words[-1]['end'] = max(words[-1]['end'], word['end'])
            else:
                words.append({'start': word['start'], 'end': word['end'], 'text': text})
    return words


def glossary_corrections():
    return [{'match': alias, 'replace': entry['canonical']}
            for entry in read_json(GLOSSARY) for alias in entry['aliases']]


def apply_corrections(words, corrections):
    """Troca apenas sequências exatas; from/to limitam a correção a um trecho em segundos."""
    for rule in corrections:
        target = [bare(t) for t in rule['match'].split()]
        require(target and all(target), f'Correção sem texto em match: {rule}')
        replacement = rule['replace'].strip()
        low, high = rule.get('from', -math.inf), rule.get('to', math.inf)
        result, i = [], 0
        while i < len(words):
            group = words[i:i + len(target)]
            if [bare(w['text']) for w in group] == target and low <= group[0]['start'] <= high:
                if replacement:
                    tail = re.search(r'[,.?!;:…]*$', group[-1]['text']).group()
                    text = replacement if re.search(r'[,.?!;:…]$', replacement) else replacement + tail
                    result.append({'start': group[0]['start'], 'end': group[-1]['end'], 'text': text})
                i += len(target)
            else:
                result.append(words[i])
                i += 1
        words = result
    return words


def keep_pause_words(words, cuts, bounds):
    """O ASR pode situar uma palavra falada dentro do silêncio vizinho. Em corte marcado com
    "pause": true nenhuma fala sai, então a palavra vai para a borda mantida mais próxima."""
    result = []
    for word in words:
        middle = (word['start'] + word['end']) / 2
        cut = next((x for x in cuts if x.get('pause') and x['sourceIn'] <= middle < x['sourceOut']), None)
        if cut:
            a, b = cut['sourceIn'], cut['sourceOut']
            after = any(abs(a - start) < .05 for start, _ in bounds) or (
                middle - a > b - middle and not any(abs(b - end) < .05 for _, end in bounds))
            word = {**word, **({'start': b + .01, 'end': b + .02} if after else {'start': a - .02, 'end': a - .01})}
        result.append(word)
    return result


# --- Legendas --------------------------------------------------------------

def stamp(ms, separator=','):
    hours, ms = divmod(round(ms), 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02}{separator}{ms:03}'


def write_sidecars(base, cues):
    """Grava base.srt e base.vtt. Não usa with_suffix: nomes podem conter pontos."""
    base = Path(base)
    base.parent.mkdir(parents=True, exist_ok=True)
    srt = '\n\n'.join(f'{i}\n{stamp(c["startMs"])} --> {stamp(c["endMs"])}\n{c["text"]}' for i, c in enumerate(cues, 1))
    vtt = '\n\n'.join(f'{stamp(c["startMs"], ".")} --> {stamp(c["endMs"], ".")}\n{c["text"]}' for c in cues)
    (base.parent / f'{base.name}.srt').write_text(srt + '\n', encoding='utf-8')
    (base.parent / f'{base.name}.vtt').write_text('WEBVTT\n\n' + vtt + '\n', encoding='utf-8')


# --- Áudio, transcrição e montagem -----------------------------------------

def join_wavs(pieces, target):
    """Junta trechos (arquivo, início, fim) de WAV 48 kHz estéreo, em amostras, sem recodificar."""
    import wave
    with wave.open(str(target), 'wb') as out:
        out.setparams((2, 2, 48000, 0, 'NONE', ''))
        for path, start, end in pieces:
            with wave.open(str(path), 'rb') as f:
                require(f.getparams()[:3] == (2, 2, 48000), f'{path}: esperado WAV estéreo de 48 kHz.')
                f.setpos(start)
                left = (f.getnframes() if end is None else end) - start
                while left > 0 and (data := f.readframes(min(left, 48000))):
                    out.writeframes(data)
                    left -= len(data) // 4


def extract_wav(runner, source, target, start=0, duration=None):
    # "-ss 0" descarta o primeiro quadro AAC (21 ms) de arquivos com priming; só busca quando preciso.
    window = (['-ss', start] if start else []) + (['-t', duration] if duration else [])
    run(runner, FFMPEG + window + ['-i', source, '-map', '0:a:0', '-vn', '-ac', '1', '-ar', '16000',
                                   '-c:a', 'pcm_s16le', target], f'áudio de análise {Path(target).name}')


def transcribe(runner, wav_path, chunk_seconds=90):
    """faster-whisper local, uma thread, em janelas curtas; não baixa modelo nem usa API."""
    import numpy as np
    from faster_whisper import WhisperModel
    runner.guard()
    model = WhisperModel(os.environ.get('MA_WHISPER_SIZE', 'small'), device='cpu', compute_type='int8',
                         cpu_threads=1, num_workers=1, local_files_only=True)
    result = []
    with wave.open(str(wav_path), 'rb') as source:
        rate, offset = source.getframerate(), 0.0
        while frames := source.readframes(chunk_seconds * rate):
            runner.guard()
            audio = np.frombuffer(frames, np.int16).astype(np.float32) / 32768
            segments, _ = model.transcribe(audio, language='pt', beam_size=3, word_timestamps=True,
                                           condition_on_previous_text=False, vad_filter=False)
            for segment in segments:
                runner.guard()
                result.append({'start': segment.start + offset, 'end': segment.end + offset, 'text': segment.text,
                               'words': [{'start': w.start + offset, 'end': w.end + offset, 'word': w.word,
                                          'probability': w.probability} for w in segment.words or []]})
            offset += len(audio) / rate
            print(f'  transcrito até {offset:.0f} s', flush=True)
    return result


def join_videos(runner, parts, listing, output):
    """Junta por cópia somente quando todos os segmentos têm os mesmos parâmetros H.264."""
    headers = set()
    for part in dict.fromkeys(parts):
        out, _ = runner.run(['ffprobe', '-v', 'error', '-threads', '1', '-select_streams', 'v:0', '-show_entries',
                             'stream=extradata', '-show_data', '-of', 'json', str(part)], 'comparar SPS/PPS')
        headers.add(read_json(out)['streams'][0]['extradata'])
    if len(headers) != 1:
        raise RuntimeError('Segmentos com parâmetros H.264 diferentes; não podem ser juntados por cópia.')
    write_concat(listing, parts)
    run(runner, FFMPEG + ['-f', 'concat', '-safe', '0', '-i', listing, '-map', '0:v:0', '-c', 'copy', output],
        'juntar vídeo')


def write_concat(listing, parts):
    lines = ["file '" + Path(p).as_posix().replace("'", "'\\''") + "'" for p in parts]
    Path(listing).write_text('\n'.join(lines) + '\n', encoding='utf-8')


def export_qa(runner, video, report):
    run(runner, [sys.executable, CHECK_EXPORT, video, '--fps', FPS, '--decode', '--report', report],
        f'validação técnica {Path(video).name}')


def loudnorm_stats(runner, video):
    _, err = run(runner, ['ffmpeg', '-hide_banner', '-nostdin', '-threads', '1', '-i', video, '-map', '0:a:0', '-vn',
                          '-af', 'loudnorm=print_format=json', '-f', 'null', os.devnull], 'medir volume')
    found = re.findall(r'\{[^{}]+\}', err.read_text(encoding='utf-8', errors='replace'))
    return json.loads(found[-1])


def measure_loudness(runner, video):
    data = loudnorm_stats(runner, video)
    return {'integratedLufs': float(data['input_i']), 'truePeakDbtp': float(data['input_tp']),
            'rangeLu': float(data['input_lra'])}


def contact_sheet(images, target, columns=4, width=360):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(str(FONT_BOLD), 18)
    tiles = []
    for path, label in images:
        with Image.open(path) as im:
            tile = im.convert('RGB').resize((width, round(im.height * width / im.width)))
        tiles.append((tile, label))
    height = max(t.height for t, _ in tiles) + 28
    rows = math.ceil(len(tiles) / columns)
    sheet = Image.new('RGB', (columns * width, rows * height), DARK[:3])
    draw = ImageDraw.Draw(sheet)
    for i, (tile, label) in enumerate(tiles):
        x, y = (i % columns) * width, (i // columns) * height
        sheet.paste(tile, (x, y))
        draw.text((x + 8, y + tile.height + 4), label, font=font, fill='white')
    sheet.save(target, quality=92)


def resources(runner):
    return {'peakProcessMiB': round(runner.peak_mib, 1), 'minimumFreeGiB': runner.low_free_gib,
            'maximumProcessMiB': MAX_PROCESS_MIB, 'minimumFreePercent': MIN_FREE_PERCENT}
