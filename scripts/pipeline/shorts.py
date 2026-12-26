"""Shorts 9:16 derivados do master aprovado, a partir de projects/<id>/shorts.json.

Uso: python scripts/pipeline/shorts.py <projeto> check|transcribe|pauses|reframe|prepare|preview|render|qa [--clip id]
O master horizontal é somente lido. Todos os tempos são segundos do master, como em edit.json.
O render exige "approval": "approved" no corte.
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import sys
import wave

import analyze
import common as c
import long
import reframe
from common import require

W, H = 1080, 1920
POST_ROLL = 4
MAX_SECONDS = 180
# Área das artes e cards: entre o cabeçalho e as legendas, com 150 px livres de cada lado.
ART_BOX, ART_CENTER_Y = (780, 820), 925
LAYOUTS = ('center', 'full')
HEADER_FADE = .22
CAPTION_FADE = .12
JOIN_FADE = .01
PAUSE_SECONDS, PAUSE_BREATH = .7, .15
# Limites conservadores: valem também para quem publica por agendador.
TEXT_LIMITS = {'title': 100, 'description': 5000, 'reels': 2200, 'tiktok': 2200}
CAPTION_SIZE = 44
CAPTION_WIDTH = 724
CAPTION_CENTER_Y = 1490
FULL_FRAME = {'height': 608, 'top': 621}
CROPPED_FRAME = {'height': 810, 'top': 520}
WEAK_WORDS = {'a', 'o', 'e', 'de', 'do', 'da', 'em', 'que', 'pra', 'para', 'uma', 'um', 'ou', 'se', 'com', 'ao', 'os', 'as'}
WEAK_LINE_END = {'a', 'o', 'e', 'de', 'do', 'da', 'em', 'que', 'pra', 'para'}


def validate(manifest):
    require(manifest.get('schemaVersion') == 1, 'schemaVersion precisa ser 1.')
    for field in ('workTitle', 'source'):
        require(isinstance(manifest.get(field), str) and manifest[field].strip(), f'Campo obrigatório: {field}')
    audio = manifest.get('audio', {})
    if 'targetLufs' in audio:
        require(-24 <= audio['targetLufs'] <= -13 and -6 <= audio.get('truePeakDbtp', -1.5) <= -1,
                'audio: use targetLufs entre -24 e -13 e truePeakDbtp entre -6 e -1.')
    clips = manifest.get('clips')
    require(isinstance(clips, list) and clips, 'Informe ao menos um corte em clips.')
    c.check_ids(clips, 'clips')
    slugs = [clip.get('slug') for clip in clips]
    require(len(set(slugs)) == len(slugs), 'slug repetido em clips.')
    for clip in clips:
        validate_clip(manifest, clip, f'corte {clip["id"]}')
    return manifest


def validate_clip(manifest, clip, label):
    for field in ('slug', 'topic', 'question', *TEXT_LIMITS):
        require(isinstance(clip.get(field), str) and clip[field].strip(), f'{label}: campo obrigatório: {field}')
    for field, limit in TEXT_LIMITS.items():
        require(len(clip[field]) <= limit, f'{label}: {field} tem {len(clip[field])} caracteres; o limite é {limit}.')
    for name, text in (('YouTube', f'{clip["title"]} {clip["description"]}'), ('reels', clip['reels']), ('tiktok', clip['tiktok'])):
        tags = {t.lower() for t in re.findall(r'#\w+', text)}
        require(len(tags) <= 5, f'{label}: {name} tem {len(tags)} hashtags; use no máximo 5.')
    require(len({clip[k].strip() for k in ('description', 'reels', 'tiktok')}) == 3,
            f'{label}: escreva um texto próprio para cada plataforma em description, reels e tiktok.')
    require(not set(clip['slug']) & set('/\\:*?"<>|'), f'{label}: slug com caractere inválido.')
    require(clip.get('phase') in ('before', 'after', None), f'{label}: phase deve ser before, after ou null.')
    require(clip.get('approval') in ('proposed', 'approved'), f'{label}: approval deve ser proposed ou approved.')
    if clip.get('phase') == 'before':
        require((manifest.get('release') or {}).get('date'), f'{label}: phase before exige release.date aprovada.')

    require(('parts' in clip) != ('sourceIn' in clip or 'sourceOut' in clip),
            f'{label}: informe sourceIn e sourceOut, ou uma lista parts com os momentos a juntar.')
    parts = clip['parts'] if 'parts' in clip else [{'sourceIn': clip.get('sourceIn'), 'sourceOut': clip.get('sourceOut')}]
    require(isinstance(parts, list) and parts, f'{label}: parts precisa de ao menos um momento.')
    cuts, inserts, notes = (clip.setdefault(k, []) for k in ('cuts', 'insertions', 'notes'))
    for name, items in (('cuts', cuts), ('insertions', inserts), ('notes', notes)):
        c.check_ids(items, f'{label}: {name}')
    for name, items in (('parts', parts), ('cuts', cuts), ('insertions', inserts), ('notes', notes)):
        for i, item in enumerate(items, 1):
            where = f'{label}: {name}/{item.get("id", i)}'
            c.check_range(item, where)
            item['sourceIn'], item['sourceOut'] = long.snap(item['sourceIn']), long.snap(item['sourceOut'])
            require(item['sourceOut'] > item['sourceIn'], f'{where}: menor que um quadro.')
        ordered = sorted(items, key=lambda x: x['sourceIn'])
        for a, b in zip(ordered, ordered[1:]):
            require(a['sourceOut'] <= b['sourceIn'], f'{label}: {name} se sobrepõem perto de {b["sourceIn"]:.2f} s.')
    clip['parts'] = parts
    clip.pop('sourceIn', None), clip.pop('sourceOut', None)

    timeline = Timeline(clip, label)
    require(timeline.duration + POST_ROLL <= MAX_SECONDS, f'{label}: passa de {MAX_SECONDS} s com o encerramento.')
    for cut in cuts:
        timeline.part_of(cut, f'{label}: cuts/{cut["id"]}')
        require(cut.get('reason'), f'{label}: cuts/{cut["id"]}: registre o motivo em reason.')
    for item in inserts:
        where = f'{label}: insertions/{item["id"]}'
        require(item.get('layout') in LAYOUTS, f'{where}: layout deve ser center ou full; a lateral não cabe em 9:16.')
        require(isinstance(item.get('assets'), list) and len(item['assets']) == 1, f'{where}: informe uma arte em assets.')
        require(item.get('reason'), f'{where}: registre a fala ou o motivo em reason.')
        item.setdefault('fadeSeconds', .3)
        begin, end = timeline.span(item, where)
        require(end - begin > 2 * item['fadeSeconds'], f'{where}: curta demais para os fades ({end - begin:.2f} s).')
    for note in notes:
        where = f'{label}: notes/{note["id"]}'
        require(isinstance(note.get('text'), str) and note['text'].strip(), f'{where}: informe text.')
        begin, end = timeline.span(note, where)
        require(end - begin > 2 * CAPTION_FADE, f'{where}: curta demais para os fades.')
    if clip.get('crop'):
        reframe.validate(clip['crop'].get('keyframes'), label)
    for rule in clip.get('corrections', []):
        require(isinstance(rule.get('match'), str) and isinstance(rule.get('replace'), str),
                f'{label}: cada correção precisa de match e replace.')


class Timeline:
    """Momentos do master na ordem do Short, sem as pausas removidas."""

    def __init__(self, clip, label=''):
        self.parts, self.ranges, begin = [], [], 0
        for part in clip['parts']:
            start, t = begin, part['sourceIn']
            inside = sorted((x for x in clip['cuts'] if part['sourceIn'] <= x['sourceIn'] < part['sourceOut']),
                            key=lambda x: x['sourceIn'])
            for a, b in [(x['sourceIn'], x['sourceOut']) for x in inside] + [(part['sourceOut'], part['sourceOut'])]:
                frames = round((a - t) * c.FPS)
                if frames > 0:
                    self.ranges.append({'in': t, 'out': a, 'frames': frames, 'begin': begin / c.FPS, 'part': len(self.parts)})
                    begin += frames
                t = b
            require(begin > start, f'{label}: os cortes removem um momento inteiro.')
            self.parts.append({'in': part['sourceIn'], 'out': part['sourceOut'], 'begin': start / c.FPS, 'end': begin / c.FPS})
        self.duration = begin / c.FPS

    def part_of(self, item, label):
        index = next((i for i, p in enumerate(self.parts) if p['in'] <= item['sourceIn'] and item['sourceOut'] <= p['out']), None)
        require(index is not None, f'{label}: precisa ficar dentro de um único momento do corte.')
        return index

    def out(self, t, part):
        """Tempo do master para o Short; um instante removido cai na emenda."""
        ranges = [x for x in self.ranges if x['part'] == part]
        for x in ranges:
            if t < x['out']:
                return x['begin'] + max(0, t - x['in'])
        return self.parts[part]['end']

    def span(self, item, label=''):
        part = self.part_of(item, label)
        return self.out(item['sourceIn'], part), self.out(item['sourceOut'], part)

    def kept(self, t):
        return next((x for x in self.ranges if x['in'] <= t < x['out']), None)


def release_text(manifest):
    release = manifest.get('release') or {}
    return release['date'] + (f' às {release["time"]}' if release.get('time') else '')


# --- Legendas --------------------------------------------------------------

def caption_font(size=CAPTION_SIZE):
    from PIL import ImageFont
    return ImageFont.truetype(str(c.FONT_BOLD), size)


def wrap(text, font, max_width=CAPTION_WIDTH):
    if font.getlength(text) <= max_width:
        return [text]
    words, choices = text.split(), []
    for i in range(1, len(words)):
        first, second = ' '.join(words[:i]), ' '.join(words[i:])
        a, b = font.getlength(first), font.getlength(second)
        if max(a, b) <= max_width:
            choices.append((abs(a - b) + (100 if words[i - 1].lower() in WEAK_LINE_END else 0), first, second))
    return list(min(choices)[1:]) if choices else None


def build_captions(words, duration, font):
    """Divide a fala em frases usando os limites reais das palavras."""
    n = len(words)
    costs, steps = [math.inf] * n + [0], [None] * (n + 1)
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, min(n, i + 20) + 1):
            group = words[i:j]
            length = group[-1]['end'] - group[0]['start']
            if j > i + 1 and (length > 4.8 or group[-1]['start'] - group[-2]['end'] > .65):
                break
            if wrap(' '.join(w['text'] for w in group), font) is None:
                break
            last = group[-1]['text']
            penalty = 4 + 1.2 * (length - 2.6) ** 2
            penalty += 30 if length < .8 else 0
            penalty += 14 if len(group) == 1 else 0
            penalty += 16 if c.bare(last) in WEAK_WORDS else 0
            penalty -= 4 if last.endswith(('.', '?', '!')) else 1.5 if last.endswith(',') else 0
            if penalty + costs[j] < costs[i]:
                costs[i], steps[i] = penalty + costs[j], j
    groups, i = [], 0
    while i < n:
        require(steps[i] is not None, f'Não foi possível dividir a legenda perto de "{words[i]["text"]}".')
        groups.append(words[i:steps[i]])
        i = steps[i]
    cues = []
    for i, group in enumerate(groups):
        start = max(0, group[0]['start'] - .03)
        # Uma palavra isolada fica ao menos 0,8 s, se a próxima legenda deixar.
        end = min(duration, max(group[-1]['end'] + .06, start + .8))
        if i + 1 < len(groups):
            end = min(end, max(start + .04, groups[i + 1][0]['start'] - .03))
        text = '\n'.join(wrap(' '.join(w['text'] for w in group), font))
        require(end > start, f'Legenda sem duração: "{text}". Corrija o tempo na transcrição.')
        cues.append({'startMs': round(start * 1000), 'endMs': round(end * 1000), 'text': text})
    return cues


def clip_captions(words, timeline, font):
    """Legendas por momento: uma frase nunca atravessa a emenda entre dois momentos."""
    cues = []
    for index, part in enumerate(timeline.parts):
        kept = []
        for w in words:
            x = timeline.kept((w['start'] + w['end']) / 2)
            if x and x['part'] == index:
                kept.append({**w, 'start': timeline.out(max(w['start'], x['in']), index) - part['begin'],
                             'end': x['begin'] + min(w['end'], x['out']) - x['in'] - part['begin']})
        shift = round(part['begin'] * 1000)
        cues += [{**q, 'startMs': q['startMs'] + shift, 'endMs': q['endMs'] + shift}
                 for q in build_captions(kept, part['end'] - part['begin'], font)]
    return cues


def split_words(words, timeline):
    """Palavras com começo e fim em lados diferentes de um corte; provável fala cortada no meio."""
    found = []
    for x in timeline.ranges:
        for edge in (x['in'], x['out']):
            found += [f'"{w["text"]}" em {edge:.2f} s' for w in words if w['start'] + .08 < edge < w['end'] - .08]
    return found


def ass_time(ms):
    hours, cs = divmod(round(ms / 10), 360000)
    minutes, cs = divmod(cs, 6000)
    seconds, cs = divmod(cs, 100)
    return f'{hours}:{minutes:02}:{seconds:02}.{cs:02}'


def rounded_box(w, h, r=12):
    k = .552285 * r
    return (f'm {r} 0 l {w-r} 0 b {w-r+k:.2f} 0 {w} {r-k:.2f} {w} {r} l {w} {h-r} b {w} {h-r+k:.2f} '
            f'{w-r+k:.2f} {h} {w-r} {h} l {r} {h} b {r-k:.2f} {h} 0 {h-r+k:.2f} 0 {h-r} l 0 {r} '
            f'b 0 {r-k:.2f} {r-k:.2f} 0 {r} 0')


ASS_HEADER = f'''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial,{CAPTION_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,150,150,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''


def write_ass(path, cues, font):
    events = []
    for cue in cues:
        lines = cue['text'].splitlines()
        width = min(780, max(160, round(max(font.getlength(t) for t in lines) + 52)))
        height = len(lines) * 54 + 32
        left, top = round(540 - width / 2), round(CAPTION_CENTER_Y - height / 2)
        fade = min(120, round((cue['endMs'] - cue['startMs']) / 4))
        box = (f'{{\\an7\\pos({left},{top})\\bord0\\shad0\\p1\\1c&H000000&\\1a&H44&\\fad({fade},{fade})}}'
               + rounded_box(width, height))
        text = (f'{{\\an5\\pos(540,{CAPTION_CENTER_Y})\\bord0\\shad0\\b1\\fs{CAPTION_SIZE}\\q2\\fad({fade},{fade})}}'
                + cue['text'].replace('\n', r'\N'))
        for layer, data in enumerate((box, text)):
            events.append(f'Dialogue: {layer},{ass_time(cue["startMs"])},{ass_time(cue["endMs"])},Caption,,0,0,0,,{data}')
    path.write_text(ASS_HEADER + '\n'.join(events) + '\n', encoding='utf-8')


# --- Cabeçalho e encerramento ----------------------------------------------

def centered(draw, text, y, size, color=c.WHITE, width=780):
    font = caption_font(size)
    for i, line in enumerate(text.splitlines()):
        require(font.getlength(line) <= width, f'Texto largo demais para {size}px: "{line}". Quebre em duas linhas.')
        left, top, right, _ = draw.textbbox((0, 0), line, font=font)
        draw.text((540 - (right - left) / 2 - left, y + i * size * 1.16 - top), line, font=font, fill=color)


def make_header(manifest, clip, target):
    from PIL import Image, ImageDraw
    image = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    title = manifest['workTitle']
    if '\n' not in title:
        lines = wrap(title, caption_font(50), 780)
        require(lines, 'workTitle não cabe em duas linhas no cabeçalho.')
        title = '\n'.join(lines)
    require(title.count('\n') <= 1, 'workTitle aceita no máximo duas linhas.')
    centered(draw, title, 268 - 58 * title.count('\n'), 50)
    draw.rectangle((498, 335, 582, 341), fill=c.RED)
    centered(draw, clip['topic'], 378, 40, c.GRAY)
    if clip.get('phase') == 'before':
        centered(draw, f'Review completa · {release_text(manifest)}', 474, 29)
    image.save(target)


def make_cta(manifest, clip, frame_path, target):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    with Image.open(frame_path) as source:
        frame = source.convert('RGB')
    background = frame.resize((3413, 1920), Image.Resampling.LANCZOS)
    x = (background.width - 1080) // 2
    background = background.crop((x, 0, x + 1080, 1920)).filter(ImageFilter.GaussianBlur(35))
    background = ImageEnhance.Brightness(background).enhance(.22)
    layout = FULL_FRAME
    if clip.get('crop'):
        layout = CROPPED_FRAME
        left = round(reframe.position(clip['crop']['keyframes'], clip['parts'][-1]['sourceOut']))
        frame = frame.crop((left, 0, left + reframe.CROP_W, reframe.SOURCE_H))
    background.paste(frame.resize((1080, layout['height']), Image.Resampling.LANCZOS), (0, layout['top']))
    image = background.convert('RGBA')
    image.alpha_composite(Image.new('RGBA', image.size, (7, 8, 10, 230)))
    draw = ImageDraw.Draw(image)
    with Image.open(c.LOGO) as source:
        logo = source.convert('RGBA').resize((76, 76), Image.Resampling.LANCZOS)
    font = caption_font(36)
    start = round(540 - (96 + font.getlength('@mangaatlas')) / 2)
    image.alpha_composite(logo, (start, 590))
    box = draw.textbbox((0, 0), '@mangaatlas', font=font)
    draw.text((start + 96, 628 - (box[3] - box[1]) / 2 - box[1]), '@mangaatlas', font=font, fill=c.WHITE)
    if clip.get('phase'):
        when = release_text(manifest) if clip['phase'] == 'before' else 'no canal'
        centered(draw, f'Review completa\n{when}', 755, 72)
    centered(draw, clip['question'], 1030, 43)
    draw.rectangle((498, 1220, 582, 1226), fill=c.RED)
    centered(draw, 'CURTA · COMENTE · SIGA', 1254, 30)
    image.convert('RGB').save(target)


# --- Artes e filtros --------------------------------------------------------

def art_plate(item, path, target):
    if item['layout'] == 'full':
        long.full_plate([path], '', target, (W, H))
    else:
        long.framed_art(path, ART_BOX, (W, H), ART_CENTER_Y).save(target)


def range_graph(clip, timeline, x):
    """Um trecho contínuo do master. A câmera nunca muda de tamanho; artes, cabeçalho e legendas
    seguem o relógio do Short, então uma emenda no meio delas não reinicia o fade."""
    seconds, begin = x['frames'] / c.FPS, x['begin']
    layout, crop = FULL_FRAME, ''
    if clip.get('crop'):
        layout = CROPPED_FRAME
        crop = (f'scale={reframe.SOURCE_W}:{reframe.SOURCE_H},crop={reframe.CROP_W}:{reframe.SOURCE_H}:'
                f"x='{reframe.expression(clip['crop']['keyframes'], x['in'])}':y=0,")
    graph = (
        f'[0:v]setpts=PTS-STARTPTS,fps={c.FPS},split=2[background][foreground];'
        '[background]scale=570:320,crop=180:320,gblur=sigma=9,format=rgb24,'
        f'colorchannelmixer=rr=.22:gg=.22:bb=.22,scale={W}:{H},format=yuv420p[bg];'
        f'[foreground]{crop}scale={W}:{layout["height"]}[fg];[bg][fg]overlay=0:{layout["top"]}:shortest=1[base];')
    layers = [('header.png', 0, timeline.duration, HEADER_FADE)]
    for name, items in (('art', clip['insertions']), ('note', clip['notes'])):
        for item in items:
            a, b = timeline.span(item)
            if a < begin + seconds and b > begin:
                layers.append((f'{name}-{item["id"]}.png', a, b - a, item.get('fadeSeconds', CAPTION_FADE)))
    base = 'base'
    for i, (_, start, length, fade) in enumerate(layers, 1):
        graph += long.layer(i, f'l{i}', begin, start, length, fade)
        graph += f'[{base}][l{i}]overlay=0:0:shortest=1[o{i}];'
        base = f'o{i}'
    graph += (f'[{base}]setpts=PTS+{begin:.6f}/TB,ass=filename=captions.ass:fontsdir=../../fonts,'
              f'setpts=PTS-{begin:.6f}/TB,{c.COLOR}[v]')
    return graph, [name for name, *_ in layers]


# --- Etapas ----------------------------------------------------------------

class Shorts:
    def __init__(self, project):
        self.root = c.project_dir(project)
        self.manifest = validate(c.read_json(self.root / 'shorts.json'))
        self.source = c.media_path(self.manifest['source'])
        self.delivery = c.media_root() / project
        self.runner = c.make_runner(self.root / 'qa/logs')

    def folder(self, clip):
        path = self.root / 'clips' / clip['id']
        path.mkdir(parents=True, exist_ok=True)
        return path

    def output(self, clip):
        return self.delivery / f'{clip["slug"]}.mp4'

    def work(self, clip):
        return self.delivery / 'work' / clip['id']

    def transcribe(self, clip):
        """Transcreve cada momento inteiro, com as pausas: mudar um corte não exige transcrever de novo."""
        folder = self.root / 'source'
        folder.mkdir(exist_ok=True)
        segments, parts = [], [[p['sourceIn'], p['sourceOut']] for p in clip['parts']]
        for i, (start, end) in enumerate(parts, 1):
            wav_path = folder / f'{clip["id"]}-{i}.wav'
            c.extract_wav(self.runner, self.source, wav_path, start, end - start)
            for segment in c.transcribe(self.runner, wav_path):
                for item in (segment, *segment['words']):
                    item['start'], item['end'] = item['start'] + start, item['end'] + start
                segments.append(segment)
        c.write_json(folder / f'{clip["id"]}.asr.json', {'parts': parts, 'segments': segments})
        for segment in segments:
            print(f'{segment["start"]:.2f}–{segment["end"]:.2f}: {segment["text"].strip()}')

    def words(self, clip):
        path = self.root / 'source' / f'{clip["id"]}.asr.json'
        require(path.exists(), f'Transcreva o corte {clip["id"]} antes de preparar.')
        data = c.read_json(path)
        for part in clip['parts']:
            require(any(a <= part['sourceIn'] and part['sourceOut'] <= b for a, b in data['parts']),
                    f'{clip["id"]}: o momento {part["sourceIn"]:.2f}–{part["sourceOut"]:.2f} não foi transcrito. Rode transcribe de novo.')
        return c.apply_corrections(c.tokenize(data['segments']), c.glossary_corrections() + clip.get('corrections', []))

    def captions(self, clip):
        words = c.keep_pause_words(self.words(clip), clip['cuts'], [(p['sourceIn'], p['sourceOut']) for p in clip['parts']])
        return clip_captions(words, Timeline(clip), caption_font())

    def pauses(self, clip):
        """Propõe pausas e retomadas para cuts; só vale depois de copiado para shorts.json."""
        folder, cuts, retakes = self.folder(clip), [], []
        asr = self.root / 'source' / f'{clip["id"]}.asr.json'
        words = self.words(clip) if asr.exists() else []
        for part in clip['parts']:
            start, duration = part['sourceIn'], part['sourceOut'] - part['sourceIn']
            wav = folder / 'pauses.wav'
            c.extract_wav(self.runner, self.source, wav, start, duration)
            silences = analyze.find_silences(self.runner, wav, duration, .4)
            wav.unlink()
            for cut in analyze.pause_cuts(silences, duration, PAUSE_SECONDS, PAUSE_BREATH):
                cut.pop('audioFadeMs')
                cuts.append({**cut, 'id': f'pausa-{len(cuts) + 1:02}', 'sourceIn': round(cut['sourceIn'] + start, 3),
                             'sourceOut': round(cut['sourceOut'] + start, 3)})
            retakes += analyze.find_retakes([w for w in words if start <= w['start'] < part['sourceOut']])
        c.write_json(folder / 'proposed-cuts.json', {'status': 'proposto; copiar para cuts somente após revisão',
                                                     'cuts': cuts, 'retakes': retakes})
        for cut in cuts:
            print(f'{cut["sourceIn"]:.2f}–{cut["sourceOut"]:.2f}: {cut["reason"]}')
        for x in retakes:
            print(f'{x["sourceIn"]:.2f}–{x["sourceOut"]:.2f}: possível retomada, sai “{x["firstAttempt"]}”')
        print(f'{clip["id"]}: {len(cuts)} pausa(s), {sum(x["sourceOut"] - x["sourceIn"] for x in cuts):.1f} s; '
              f'{"sem transcrição para procurar retomadas" if not words else f"{len(retakes)} possível(is) retomada(s)"}')

    def prepare(self, clip):
        folder, timeline = self.folder(clip), Timeline(clip)
        last = folder / 'last-source.png'
        c.run(self.runner, c.FFMPEG + ['-ss', timeline.ranges[-1]['out'] - 1 / c.FPS, '-i', self.source,
                                       '-frames:v', '1', '-vf', 'scale=1920:1080', last], f'{clip["id"]}: último quadro')
        cues = self.captions(clip)
        for problem in split_words(self.words(clip), timeline):
            print(f'  conferir: um corte pode partir a palavra {problem}')
        for item in clip['insertions']:
            path = self.root / 'assets' / item['assets'][0]
            require(path.is_file(), f'insertions/{item["id"]}: arte não encontrada: {path}')
            art_plate(item, path, folder / f'art-{item["id"]}.png')
        for note in clip['notes']:
            long.note_plate(note['text'], folder / f'note-{note["id"]}.png', (W, H), CAPTION_SIZE, 780, 1300)
        make_header(self.manifest, clip, folder / 'header.png')
        make_cta(self.manifest, clip, last, folder / 'cta.png')
        write_ass(folder / 'captions.ass', cues, caption_font())
        c.write_sidecars(folder / 'captions', cues)
        fonts = self.root / 'fonts'
        fonts.mkdir(exist_ok=True)
        shutil.copy2(c.FONT_BOLD, fonts / c.FONT_BOLD.name)
        phase = {'before': f'antes da estreia ({release_text(self.manifest)})' if clip.get('phase') == 'before' else '',
                 'after': 'depois da estreia; confirmar a publicação da review antes de postar'}.get(clip.get('phase'), 'independente')
        (folder / 'publishing.md').write_text(
            f'# {clip["id"]}\n\nFase: {phase}. Nenhum upload ou agendamento realizado.\n\n'
            f'## YouTube Shorts\n\nTítulo: {clip["title"]}\n\n{clip["description"]}\n\n'
            f'## Instagram Reels\n\n{clip["reels"]}\n\n## TikTok\n\n{clip["tiktok"]}\n', encoding='utf-8')
        print(f'{clip["id"]}: {timeline.duration + POST_ROLL:.2f} s, {len(timeline.ranges)} trecho(s), {len(cues)} legendas')

    def render_speech(self, clip):
        """Renderiza cada trecho uma vez; a prévia e o render usam os mesmos arquivos."""
        # O filtro ass e o fontsdir usam caminhos relativos: evita escapar "C:" no FFmpeg.
        folder, timeline, work = self.folder(clip), Timeline(clip), self.work(clip)
        os.chdir(folder)
        work.mkdir(parents=True, exist_ok=True)
        stat, targets = self.source.stat(), []
        for i, x in enumerate(timeline.ranges, 1):
            graph, plates = range_graph(clip, timeline, x)
            digest = hashlib.sha256(json.dumps([str(self.source), stat.st_size, stat.st_mtime_ns, x, graph, c.H264]).encode())
            for name in (*plates, 'captions.ass'):
                digest.update((folder / name).read_bytes())
            target = work / f'seg-{digest.hexdigest()[:20]}.mp4'
            targets.append(target)
            if target.exists():
                continue
            seconds = x['frames'] / c.FPS + .5
            # Lê um pouco além do trecho e limita por quadros, para não faltar o último.
            args = ['-ss', f'{x["in"]:.6f}', '-t', f'{seconds:.6f}', '-i', self.source]
            for name in plates:
                args += ['-loop', '1', '-framerate', c.FPS, '-t', f'{seconds:.6f}', '-threads', '1', '-i', name]
            partial = target.with_name(target.stem + '.partial.mp4')
            c.run(self.runner, c.FFMPEG + args + ['-filter_complex', graph, '-map', '[v]', '-an', '-frames:v',
                                                  x['frames'], *c.H264, partial], f'{clip["id"]}: trecho {i}/{len(timeline.ranges)}')
            os.replace(partial, target)
        return targets

    def speech_audio(self, clip, target, rate=48000, channels=2, fade=JOIN_FADE):
        """Junta a fala dos trechos; um fade de 10 ms em cada emenda evita estalo."""
        ranges = Timeline(clip).ranges
        args, graph = [], ''
        for i, x in enumerate(ranges):
            seconds = x['frames'] / c.FPS
            args += [*(['-ss', f'{x["in"]:.6f}'] if x['in'] else []), '-t', f'{seconds:.6f}', '-vn', '-i', self.source]
            graph += (f'[{i}:a:0]aresample={rate},asetpts=PTS-STARTPTS,apad=whole_dur={seconds:.6f},atrim=duration={seconds:.6f}'
                      + (f',afade=t=in:st=0:d={fade}' if fade and i else '')
                      + (f',afade=t=out:st={seconds - fade:.6f}:d={fade}' if fade and i + 1 < len(ranges) else '')
                      + f',aformat=sample_fmts=s16:channel_layouts={"stereo" if channels == 2 else "mono"}[a{i}];')
        graph += ''.join(f'[a{i}]' for i in range(len(ranges))) + f'concat=n={len(ranges)}:v=0:a=1[a]'
        c.run(self.runner, c.FFMPEG + args + ['-filter_complex', graph, '-map', '[a]', '-c:a', 'pcm_s16le', target],
              f'{clip["id"]}: áudio')

    def gain(self, wav):
        """Ganho fixo até o alvo, limitado pelo pico: corrige o volume sem comprimir a voz nem tratar duas vezes."""
        audio = self.manifest.get('audio', {})
        if 'targetLufs' not in audio:
            return 0.0
        measured = c.measure_loudness(self.runner, wav)
        wanted = audio['targetLufs'] - measured['integratedLufs']
        if abs(wanted) < 1:
            return 0.0
        allowed = audio.get('truePeakDbtp', -1.5) - measured['truePeakDbtp']
        if wanted > allowed + .5:
            print(f'  volume: o pico limita o ganho a {allowed:.1f} dB; o alvo pedia {wanted:.1f} dB')
        return round(min(wanted, allowed), 2)

    def frame(self, video, seconds, target):
        c.run(self.runner, c.FFMPEG + ['-ss', seconds, '-i', video, '-frames:v', '1', target], f'quadro em {seconds:.2f} s')

    def reframe(self, clip):
        """Propõe o recorte e desenha a janela sobre quadros reais; só vale depois de copiado para shorts.json."""
        from PIL import Image, ImageDraw
        folder, timeline = self.folder(clip) / 'reframe', Timeline(clip)
        folder.mkdir(exist_ok=True)
        keyframes = []
        for part in sorted(clip['parts'], key=lambda x: x['sourceIn']):
            start, end = part['sourceIn'], part['sourceOut']
            points = reframe.suggest(reframe.sample(self.runner, self.source, start, end - start, folder / 'samples.gray'))
            keyframes += [{'t': round(p['t'] + start, 3), 'x': p['x']} for p in points if p['t'] + start < end - .1]
            # O ponto final segura a posição, para o próximo momento não puxar o recorte deste.
            keyframes.append({'t': round(end - .01, 3), 'x': keyframes[-1]['x']})
        c.write_json(folder / 'proposal.json', {'crop': {'keyframes': keyframes}})
        images = []
        for i in range(8):
            moment = timeline.duration * (i + .5) / 8
            x = next(x for x in timeline.ranges if moment < x['begin'] + x['frames'] / c.FPS)
            t = x['in'] + moment - x['begin']
            path = folder / f'frame-{i}.jpg'
            self.frame(self.source, t, path)
            with Image.open(path) as source:
                image = source.convert('RGB').resize((960, 540))
            x = reframe.position(keyframes, t) / 2
            ImageDraw.Draw(image).rectangle((x, 1, x + reframe.CROP_W / 2 - 1, 538), outline=c.RED[:3], width=6)
            image.save(path, quality=92)
            images.append((path, f'{t:.1f} s'))
        c.contact_sheet(images, folder / 'contact-sheet.jpg')
        print(f'Proposta: {folder / "proposal.json"}; conferir {folder / "contact-sheet.jpg"} antes de copiar crop para shorts.json.')

    def moments(self, clip):
        """Instantes que merecem conferência: início, emendas, artes e fim da fala."""
        timeline = Timeline(clip)
        times = {.1: 'início', timeline.duration / 2: 'meio', timeline.duration - 1 / c.FPS: 'fim da fala'}
        for x in timeline.ranges[1:]:
            times |= {x['begin'] - .04: 'emenda', x['begin'] + .04: 'emenda'}
        for item in clip['insertions'] + clip['notes']:
            a, b = timeline.span(item)
            times |= {a + .15: item['id'], (a + b) / 2: item['id'], b - .15: item['id']}
        return times

    def preview(self, clip):
        self.delivery.mkdir(parents=True, exist_ok=True)
        c.require_free_disk(self.delivery, 3)
        self.prepare(clip)
        videos, timeline, folder = self.render_speech(clip), Timeline(clip), self.folder(clip) / 'preview'
        folder.mkdir(exist_ok=True)
        images = []
        for i, (t, label) in enumerate(sorted(self.moments(clip).items())):
            index = max(k for k, x in enumerate(timeline.ranges) if x['begin'] <= t + 1e-6)
            path = folder / f'frame-{i:02}.jpg'
            self.frame(videos[index], max(0, t - timeline.ranges[index]['begin']), path)
            images.append((path, f'{label} {t:.2f} s'))
        images.append((self.folder(clip) / 'cta.png', 'encerramento'))
        c.contact_sheet(images, folder / 'contact-sheet.jpg')
        print(f'Prévia: {folder / "contact-sheet.jpg"}. O render reaproveita estes trechos.')

    def render(self, clip):
        require(clip['approval'] == 'approved', f'{clip["id"]} ainda não está aprovado em shorts.json.')
        output = self.output(clip)
        require(not output.exists(), f'{output} já existe. Use outro slug para uma nova versão.')
        self.delivery.mkdir(parents=True, exist_ok=True)
        c.require_free_disk(self.delivery, 3)
        self.prepare(clip)
        folder, duration, work = self.folder(clip), Timeline(clip).duration, self.work(clip)
        speech = self.render_speech(clip)
        end, joined, partial, wav = (work / n for n in ('cta.mp4', 'joined.mp4', 'final.mp4', 'speech.wav'))
        c.run(self.runner, c.FFMPEG + ['-loop', '1', '-framerate', c.FPS, '-threads', '1', '-i', folder / 'cta.png',
                                       '-vf', c.COLOR, '-an', '-frames:v', POST_ROLL * c.FPS, *c.H264, end],
              f'{clip["id"]}: encerramento')
        c.join_videos(self.runner, [*speech, end], work / 'concat.txt', joined)
        total = duration + POST_ROLL
        self.speech_audio(clip, wav)
        gain = self.gain(wav)
        c.write_json(folder / 'audio.json', {'gainDb': gain})
        audio = f'volume={gain}dB,apad=whole_dur={total:.6f},atrim=duration={total:.6f}'
        c.run(self.runner, c.FFMPEG + ['-i', joined, '-i', wav,
                                       '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', audio, '-c:a', 'aac',
                                       '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', partial],
              f'{clip["id"]}: áudio e entrega')
        os.replace(partial, output)
        for suffix in ('srt', 'vtt'):
            shutil.copy2(folder / f'captions.{suffix}', self.delivery / f'{clip["slug"]}.{suffix}')
        shutil.rmtree(work)
        print(f'ENTREGUE {output}')

    def qa(self, clip):
        output, duration = self.output(clip), Timeline(clip).duration
        require(output.exists(), f'Renderize {clip["id"]} antes da validação.')
        folder = self.folder(clip) / 'qa'
        folder.mkdir(exist_ok=True)
        c.export_qa(self.runner, output, folder / 'export.json')
        times = {(cue['startMs'] + cue['endMs']) / 2000: 'legenda' for cue in self.captions(clip)} | self.moments(clip)
        times |= {duration + .1: 'encerramento', duration + 2: 'encerramento'}
        frames = []
        for i, t in enumerate(sorted(times)):
            path = folder / f'sample-{i:02}.jpg'
            self.frame(output, t, path)
            frames.append((path, f'{times[t]} {t:.2f} s'))
        c.contact_sheet(frames, folder / 'contact-sheet.jpg')
        self.speech_audio(clip, folder / 'reference.wav', 16000, 1, fade=0)
        gain = c.read_json(self.folder(clip) / 'audio.json')['gainDb']
        report = compare_audio(self.runner, duration, output, folder, gain)
        report.update(id=clip['id'], loudness=c.measure_loudness(self.runner, output),
                      manualListening='pendente', windowsPlayer='pendente')
        c.write_json(folder / 'audio.json', report)
        require(report['passed'], f'{clip["id"]}: o áudio não corresponde ao master; veja {folder / "audio.json"}')
        print(f'{clip["id"]}: validação técnica aprovada; conferir {folder / "contact-sheet.jpg"} e ouvir o áudio.')


def compare_audio(runner, duration, output, folder, expected_gain=0.0):
    """Confere conteúdo, atraso e ganho contra a fala do master, e silêncio no encerramento."""
    import numpy as np

    def read(path):
        with wave.open(str(path), 'rb') as f:
            return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    c.extract_wav(runner, output, folder / 'delivery.wav')
    reference, delivery = read(folder / 'reference.wav'), read(folder / 'delivery.wav')
    n = min(len(reference), len(delivery), round(duration * 16000))
    a, b = reference[:n] - reference[:n].mean(), delivery[:n] - delivery[:n].mean()
    size = 1 << (2 * n - 1).bit_length()
    correlation = np.fft.irfft(np.fft.rfft(b, size) * np.conj(np.fft.rfft(a, size)), size)
    lag = int(np.argmax(np.concatenate((correlation[-1600:], correlation[:1601])))) - 1600
    a, b = (a[:n - lag], b[lag:]) if lag >= 0 else (a[-lag:], b[:lag])
    coefficient = float(np.corrcoef(a, b)[0, 1])
    gain = float(20 * np.log10(np.sqrt(np.mean(b ** 2)) / np.sqrt(np.mean(a ** 2))))
    tail = delivery[round((duration + .15) * 16000):]
    silence = float(np.max(np.abs(tail))) if len(tail) else 1.0
    return {'correlation': coefficient, 'lagMs': lag / 16, 'gainDb': gain, 'expectedGainDb': expected_gain, 'ctaPeak': silence,
            'passed': coefficient > .98 and abs(lag / 16) < 10 and abs(gain - expected_gain) < .5 and silence < .001}


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    parser.add_argument('step', choices=['check', 'transcribe', 'pauses', 'reframe', 'prepare', 'preview', 'render', 'qa'])
    parser.add_argument('--clip', help='processar somente este corte')
    args = parser.parse_args()
    shorts = Shorts(args.project)
    clips = [clip for clip in shorts.manifest['clips'] if args.clip in (None, clip['id'])]
    require(clips, f'Corte não encontrado: {args.clip}')
    if args.step == 'check':
        print(f'shorts.json válido: {len(clips)} corte(s)')
        return
    require(shorts.source.is_file(), f'Master não encontrado: {shorts.source}')
    if args.step == 'render' and args.clip is None:
        clips = [clip for clip in clips if clip['approval'] == 'approved' and not shorts.output(clip).exists()]
        require(clips, 'Nenhum corte aprovado pendente de render.')
    for clip in clips:
        getattr(shorts, args.step)(clip)
    c.write_json(shorts.root / 'qa' / f'{args.step}-resources.json', c.resources(shorts.runner))


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError, MemoryError, RuntimeError) as error:
        sys.exit(f'ERRO: {error}')
