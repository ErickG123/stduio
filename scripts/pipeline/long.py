"""Vídeo horizontal 16:9 a partir de projects/<id>/edit.json.

Uso: python scripts/pipeline/long.py <projeto> check|transcribe|plates|captions|preview|render|qa|clean
                                     [--event id]
Cada trecho renderizado fica guardado em disco e só é refeito quando algo dele muda. Uma revisão
altera edit.json e a versão; não precisa de um novo script. A gravação original é somente lida.
"""
import argparse
import hashlib
import json
import os
import re
import sys

import common as c
from common import require

W, H = 1920, 1080
RAIL = {'x': 416, 'panel': 392, 'y': 117}
CAPTION_FADE = .12
LAYOUTS = ('rail', 'center', 'full')
# Peças fixas do canal (npm run brand), ligadas por "intro": true e "endScreen": true em edit.json.
BRAND_PIECES = {'intro': 'intro.mp4', 'endScreen': 'tela-final.mp4'}


def snap(seconds):
    """Todos os tempos caem na grade de quadros, para áudio e vídeo não acumularem diferença."""
    return round(seconds * c.FPS) / c.FPS


def validate(manifest):
    require(manifest.get('schemaVersion') == 1, 'schemaVersion precisa ser 1.')
    for field in ('source', 'output'):
        require(isinstance(manifest.get(field), str) and manifest[field].strip(), f'Campo obrigatório: {field}')
    require(not set(manifest['output']) & set('/\\:*?"<>|'), 'output é o nome do arquivo, sem pasta nem extensão.')
    require(isinstance(manifest.get('version'), int) and manifest['version'] > 0, 'version precisa ser inteiro positivo.')
    require(c.is_time(manifest.get('sourceDuration')) and manifest['sourceDuration'] > 0, 'Informe sourceDuration em segundos.')
    cuts, inserts, notes = (manifest.setdefault(k, []) for k in ('cuts', 'insertions', 'notes'))
    for name, items in (('cuts', cuts), ('insertions', inserts), ('notes', notes)):
        c.check_ids(items, name)
        for item in items:
            c.check_range(item, f'{name}/{item["id"]}')
            require(item['sourceOut'] <= manifest['sourceDuration'] + .05, f'{name}/{item["id"]}: passa do fim da gravação.')
            item['sourceIn'], item['sourceOut'] = snap(item['sourceIn']), snap(item['sourceOut'])
            require(item['sourceOut'] > item['sourceIn'], f'{name}/{item["id"]}: menor que um quadro.')
    for name, items in (('cuts', cuts), ('insertions', inserts), ('notes', notes)):
        items.sort(key=lambda i: i['sourceIn'])
        for a, b in zip(items, items[1:]):
            require(a['sourceOut'] <= b['sourceIn'], f'{name}: {a["id"]} e {b["id"]} se sobrepõem.')
    for cut in cuts:
        require(cut.get('reason'), f'cuts/{cut["id"]}: registre o motivo do corte em reason.')
    for item in inserts:
        label = f'insertions/{item["id"]}'
        require(item.get('layout') in LAYOUTS, f'{label}: layout deve ser rail, center ou full.')
        require(isinstance(item.get('assets'), list) and 1 <= len(item['assets']) <= (2 if item['layout'] == 'rail' else 1),
                f'{label}: informe assets (até 2 na lateral, 1 nos demais).')
        require(item.get('reason'), f'{label}: registre a fala ou o motivo em reason.')
        item.setdefault('fadeSeconds', .3)
    for note in notes:
        require(isinstance(note.get('text'), str) and note['text'].strip(), f'notes/{note["id"]}: informe text.')
    audio = manifest.get('audio', {})
    if 'targetLufs' in audio:
        require(-24 <= audio['targetLufs'] <= -13 and -6 <= audio.get('truePeakDbtp', -1.5) <= -1,
                'audio: use targetLufs entre -24 e -13 e truePeakDbtp entre -6 e -1.')
        require(not audio.get('gainDb'), 'audio: use targetLufs ou gainDb, não os dois.')
    for key in BRAND_PIECES:
        require(isinstance(manifest.setdefault(key, False), bool), f'{key} deve ser true ou false.')
    timeline = Timeline(manifest)
    for item in inserts:
        length = timeline.out(item['sourceOut']) - timeline.out(item['sourceIn'])
        require(length > 2 * item['fadeSeconds'], f'insertions/{item["id"]}: curta demais para os fades ({length:.2f} s).')
    for note in notes:
        require(timeline.out(note['sourceOut']) - timeline.out(note['sourceIn']) > 2 * CAPTION_FADE,
                f'notes/{note["id"]}: curta demais para os fades.')
    return manifest


class Timeline:
    """Mapa único da gravação para a saída, usado por vídeo, áudio, artes e legendas."""

    def __init__(self, manifest):
        self.cuts = [(x['sourceIn'], x['sourceOut']) for x in manifest['cuts']]
        self.end = int(manifest['sourceDuration'] * c.FPS) / c.FPS
        self.manifest = manifest
        require(self.duration > 0, 'Os cortes removem o vídeo inteiro.')

    def out(self, t):
        return t - sum(min(t, b) - a for a, b in self.cuts if a < t)

    @property
    def duration(self):
        return self.out(self.end)

    def removed(self, t):
        return any(a <= t < b for a, b in self.cuts)

    def segments(self):
        inserts = self.manifest['insertions']
        points = {0.0, self.end}
        for a, b in self.cuts + [(i['sourceIn'], i['sourceOut']) for i in inserts]:
            points |= {t for t in (a, b) if 0 < t < self.end}
        points, result = sorted(points), []
        for a, b in zip(points, points[1:]):
            middle = (a + b) / 2
            if self.removed(middle):
                continue
            event = next((i for i in inserts if i['sourceIn'] <= middle < i['sourceOut']), None)
            result.append({'sourceIn': a, 'sourceOut': b, 'frames': round((b - a) * c.FPS), 'event': event,
                           'notes': [n for n in self.manifest['notes'] if n['sourceIn'] < b and n['sourceOut'] > a]})
        return result


# --- Artes -----------------------------------------------------------------

def font(size):
    from PIL import ImageFont
    return ImageFont.truetype(str(c.FONT_BOLD), size)


def load_art(path, width, height):
    """Capa inteira, na proporção original."""
    from PIL import Image
    with Image.open(path) as source:
        art = source.convert('RGBA')
    scale = min(width / art.width, height / art.height)
    return art.resize((round(art.width * scale), round(art.height * scale)), Image.Resampling.LANCZOS)


def rail_plate(paths, label, target):
    from PIL import Image, ImageDraw
    plate = Image.new('RGBA', (W, H), c.DARK)
    draw = ImageDraw.Draw(plate)
    width = RAIL['panel']
    draw.rectangle((0, 40, width, 44), fill=c.RED)
    draw.rectangle((0, 1036, width, 1040), fill=c.RED)
    size = next((s for s in range(28, 17, -1) if font(s).getlength(label) <= width - 32), None)
    require(size, f'Título da lateral longo demais: "{label}".')
    left, _, right, _ = draw.textbbox((0, 0), label, font=font(size))
    draw.text(((width - (right - left)) / 2 - left, 73), label, font=font(size), fill=c.WHITE)
    if len(paths) == 1:
        art = load_art(paths[0], 338, 700)
        plate.alpha_composite(art, ((width - art.width) // 2, (H - art.height) // 2 + 30))
    else:
        for path, top in zip(paths, (170, 590)):
            art = load_art(path, 330, 405)
            plate.alpha_composite(art, ((width - art.width) // 2, top + (405 - art.height) // 2))
    plate.save(target)


def center_plate(paths, _label, target):
    from PIL import Image
    with Image.open(paths[0]) as source:
        ratio = source.width / source.height
    framed_art(paths[0], (980, 980) if ratio < 1.3 else (1540, 900), (W, H), H // 2).save(target)


def framed_art(path, box, canvas, center_y):
    """Arte inteira com cantos suaves e sombra, centralizada em um quadro transparente."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    art = load_art(path, *box)
    mask = Image.new('L', art.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, art.width - 1, art.height - 1), radius=24, fill=255)
    mask = ImageChops.multiply(art.getchannel('A'), mask)
    art.putalpha(mask)
    plate = Image.new('RGBA', canvas, (0, 0, 0, 0))
    x, y = (canvas[0] - art.width) // 2, center_y - (art.height + 1) // 2
    shadow = Image.new('L', canvas, 0)
    shadow.paste(mask, (x, y + 8))
    plate.putalpha(shadow.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .75)))
    plate.alpha_composite(art, (x, y))
    return plate


def full_plate(paths, _label, target, size=(W, H)):
    """Card pronto com transparência, como os gerados por npm run cards."""
    from PIL import Image
    with Image.open(paths[0]) as source:
        require(source.size == size, f'{paths[0].name}: o layout full exige PNG de {size[0]}x{size[1]}.')
        source.convert('RGBA').save(target)


PLATES = {'rail': rail_plate, 'center': center_plate, 'full': full_plate}


def note_plate(text, target, canvas=(W, H), size=54, widest=W - 192, center_y=860):
    from PIL import Image, ImageDraw
    plate = Image.new('RGBA', canvas, (0, 0, 0, 0))
    draw = ImageDraw.Draw(plate)
    left, top, right, bottom = draw.multiline_textbbox((0, 0), text, font=font(size), align='center')
    width, height = right - left + 64, bottom - top + 42
    require(width <= widest, f'Correção larga demais: "{text}". Quebre em duas linhas.')
    x, y = (canvas[0] - width) // 2, center_y - height // 2
    draw.rounded_rectangle((x, y, x + width, y + height), radius=18, fill=(0, 0, 0, 185))
    draw.multiline_text((x + 32 - left, y + 21 - top), text, font=font(size), fill=c.WHITE, align='center')
    plate.save(target)


# --- Filtros ---------------------------------------------------------------

def layer(index, name, offset, start, length, fade):
    """Arte com fade ligado ao evento completo, mesmo quando um corte divide o evento em trechos."""
    return (f'[{index}:v]format=rgba,setpts=PTS+{offset:.6f}/TB,'
            f'fade=t=in:st={start:.6f}:d={fade}:alpha=1,'
            f'fade=t=out:st={start + length - fade - 1 / c.FPS:.6f}:d={fade}:alpha=1,setpts=PTS-{offset:.6f}/TB[{name}];')


def segment_graph(segment, timeline):
    """Uma decodificação da câmera. Lateral reduz a câmera; os outros layouts nunca mexem nela."""
    begin, seconds = timeline.out(segment['sourceIn']), segment['frames'] / c.FPS
    event = segment['event']
    graph = f'[0:v]setpts=PTS-STARTPTS,fps={c.FPS},scale={W}:{H}:flags=lanczos,setsar=1[cam];'
    base, index = 'cam', 1

    def timing(item):
        start = timeline.out(item['sourceIn']) - begin
        return max(0, -start), max(0, start), timeline.out(item['sourceOut']) - timeline.out(item['sourceIn'])

    if event:
        offset, start, length = timing(event)
        fade = event['fadeSeconds']
        graph += layer(index, 'art', offset, start, length, fade)
        if event['layout'] != 'rail':
            graph += f'[{base}][art]overlay=0:0:shortest=1:format=auto[e];'
        else:
            t = f'(t+{offset:.6f})'
            ease = f'max(0\\,min(1\\,min({t}/{fade}\\,({length - 1 / c.FPS:.6f}-{t})/{fade})))'
            graph += (f'color=c=black:s={W}x{H}:r={c.FPS}:d={seconds:.6f}[black];[black][art]overlay=0:0:shortest=1[stage];'
                      f"[{base}]scale=w='trunc(({W}-{RAIL['x']}*{ease})/2)*2':h='trunc(({H}-{2 * RAIL['y']}*{ease})/2)*2':eval=frame[small];"
                      f"[stage][small]overlay=x='{RAIL['x']}*{ease}':y='{RAIL['y']}*{ease}':shortest=1:format=auto[e];")
        base, index = 'e', 2
    for i, note in enumerate(segment['notes']):
        offset, start, length = timing(note)
        graph += layer(index, f'n{i}', offset, start, length, CAPTION_FADE)
        graph += f'[{base}][n{i}]overlay=0:0:shortest=1:format=auto[o{i}];'
        base, index = f'o{i}', index + 1
    return graph + f'[{base}]{c.COLOR}[v]'


# --- Legendas --------------------------------------------------------------

def map_words(words, timeline):
    """Leva as palavras mantidas para a saída. Palavra cortada pela metade fica no lado que a contém."""
    result = []
    for word in c.keep_pause_words(words, timeline.manifest['cuts'], [(0, timeline.end)]):
        middle = (word['start'] + word['end']) / 2
        if timeline.removed(middle) or middle >= timeline.end:
            continue
        start = timeline.out(word['start'])
        result.append({**word, 'start': start, 'end': max(start, timeline.out(min(word['end'], timeline.end)))})
    return result


def group_words(words, limit=42, seconds=6.0):
    """Blocos de até duas linhas de 42 caracteres, com quebra em pausas e fins de frase."""
    def lines(group):
        text, rows = ' '.join(w['text'] for w in group), ['']
        for token in text.split():
            if rows[-1] and len(rows[-1]) + 1 + len(token) > limit:
                rows.append(token)
            else:
                rows[-1] = f'{rows[-1]} {token}'.strip()
        return rows
    groups = []
    for word in words:
        group = groups[-1] if groups else None
        if (group is None or len(lines(group + [word])) > 2 or word['start'] - group[-1]['end'] > 1.2
                or word['end'] - group[0]['start'] > seconds
                or (group[-1]['text'].endswith(('.', '?', '!')) and len(' '.join(w['text'] for w in group)) > 20)):
            groups.append([word])
        else:
            group.append(word)
    cues = []
    for i, group in enumerate(groups):
        end = max(group[-1]['end'], group[0]['start'] + .5)
        if i + 1 < len(groups):
            end = min(end, groups[i + 1][0]['start'])
        text = '\n'.join(lines(group))
        require(end > group[0]['start'], f'Legenda sem duração: "{text}". Corrija o tempo na transcrição.')
        cues.append({'startMs': round(group[0]['start'] * 1000), 'endMs': round(end * 1000), 'text': text})
    return cues


# --- Etapas ----------------------------------------------------------------

class Long:
    def __init__(self, project):
        self.root = c.project_dir(project)
        self.manifest = validate(c.read_json(self.root / 'edit.json'))
        self.timeline = Timeline(self.manifest)
        self.source = c.media_path(self.manifest['source'])
        self.delivery = c.media_root() / project
        self.work = self.delivery / 'work'
        self.name = f'{self.manifest["output"]}-v{self.manifest["version"]}'
        self.output = self.delivery / f'{self.name}.mp4'
        self.runner = c.make_runner(self.root / 'qa/logs')

    def brand_piece(self, key):
        if not self.manifest[key]:
            return None
        path = c.media_root() / '_marca' / BRAND_PIECES[key]
        require(path.is_file(), f'{key}: peça do canal não encontrada: {path}. Rode npm run brand.')
        return path

    def brand_seconds(self, key):
        path = self.brand_piece(key)
        if not path:
            return 0.0
        out, _ = self.runner.run(['ffprobe', '-v', 'error', '-threads', '1', '-select_streams', 'v:0', '-show_entries',
                                  'stream=duration', '-of', 'json', str(path)], f'duração {key}')
        return snap(float(c.read_json(out)['streams'][0]['duration']))

    def brand_video(self, key):
        """Recodifica a peça com o mesmo preset dos trechos, para juntar por cópia."""
        source, seconds = self.brand_piece(key), self.brand_seconds(key)
        stat = source.stat()
        content = [str(source), stat.st_size, stat.st_mtime_ns, c.H264, c.COLOR]
        target = self.work / f'brand-{hashlib.sha256(json.dumps(content).encode()).hexdigest()[:20]}.mp4'
        if not target.exists():
            partial = target.with_name(target.stem + '.partial.mp4')
            # O Remotion entrega faixa completa e matriz BT.601; converter, não só rotular, evita cor alterada.
            graph = (f'[0:v]setpts=PTS-STARTPTS,fps={c.FPS},scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,'
                     f'format=yuv420p,{c.COLOR}[v]')
            c.run(self.runner, c.FFMPEG + ['-i', source, '-filter_complex', graph, '-map', '[v]', '-an',
                                           '-frames:v', round(seconds * c.FPS), *c.H264, partial], f'vídeo {key}')
            os.replace(partial, target)
        return target

    def brand_audio(self, key):
        seconds = self.brand_seconds(key)
        part = self.work / f'audio-{key}.wav'
        filters = f'aresample=48000,asetpts=PTS-STARTPTS,apad=whole_dur={seconds:.6f},atrim=duration={seconds:.6f}'
        c.run(self.runner, c.FFMPEG + ['-i', self.brand_piece(key), '-map', '0:a:0', '-vn', '-af', filters,
                                       '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', part], f'áudio {key}')
        return part

    def assets(self, event):
        paths = [self.root / 'assets' / a for a in event['assets']]
        for path in paths:
            require(path.is_file(), f'insertions/{event["id"]}: arte não encontrada: {path}')
        return paths

    def plates(self):
        folder = self.root / 'plates'
        folder.mkdir(exist_ok=True)
        for event in self.manifest['insertions']:
            PLATES[event['layout']](self.assets(event), event.get('label', ''), folder / f'{event["id"]}.png')
        for note in self.manifest['notes']:
            note_plate(note['text'], folder / f'note-{note["id"]}.png')
        print(f'{len(self.manifest["insertions"])} arte(s) e {len(self.manifest["notes"])} correção(ões) em {folder}')

    def segment_plates(self, segment):
        folder = self.root / 'plates'
        plates = [folder / f'{segment["event"]["id"]}.png'] if segment['event'] else []
        return plates + [folder / f'note-{n["id"]}.png' for n in segment['notes']]

    def segment_path(self, segment):
        """O nome vem do conteúdo: trecho igual é reaproveitado em qualquer versão."""
        source = self.source.stat()
        content = [str(self.source), source.st_size, source.st_mtime_ns, segment['sourceIn'], segment['frames'],
                   segment_graph(segment, self.timeline), c.H264]
        digest = hashlib.sha256(json.dumps(content).encode())
        for plate in self.segment_plates(segment):
            digest.update(plate.read_bytes())
        return self.work / f'seg-{digest.hexdigest()[:20]}.mp4'

    def render_segment(self, segment, label):
        target = self.segment_path(segment)
        if target.exists():
            print(f'{label}: reaproveitado')
            return target
        seconds = segment['frames'] / c.FPS
        # Meio segundo extra evita faltar o último quadro; -frames:v define o tamanho exato.
        args = ['-ss', f'{segment["sourceIn"]:.6f}', '-t', f'{seconds + .5:.6f}', '-i', self.source]
        for plate in self.segment_plates(segment):
            args += ['-loop', '1', '-framerate', c.FPS, '-t', f'{seconds + .5:.6f}', '-threads', '1', '-i', plate]
        partial = target.with_name(target.stem + '.partial.mp4')
        c.run(self.runner, c.FFMPEG + args + ['-filter_complex', segment_graph(segment, self.timeline), '-map', '[v]',
                                              '-an', '-frames:v', segment['frames'], *c.H264, partial], label)
        os.replace(partial, target)
        return target

    def prepare(self):
        self.delivery.mkdir(parents=True, exist_ok=True)
        self.work.mkdir(exist_ok=True)
        self.plates()

    def transcribe(self):
        wav = self.root / 'source' / 'audio-16k-mono.wav'
        wav.parent.mkdir(exist_ok=True)
        c.extract_wav(self.runner, self.source, wav)
        c.write_json(self.root / 'transcript.raw.json', c.transcribe(self.runner, wav))

    def captions(self):
        path = self.root / 'transcript.raw.json'
        require(path.exists(), 'Rode transcribe antes de gerar as legendas.')
        words = c.apply_corrections(c.tokenize(c.read_json(path)),
                                    c.glossary_corrections() + self.manifest.get('corrections', []))
        cues = group_words(map_words(words, self.timeline))
        offset = round(self.brand_seconds('intro') * 1000)
        cues = [{**q, 'startMs': q['startMs'] + offset, 'endMs': q['endMs'] + offset} for q in cues]
        self.delivery.mkdir(parents=True, exist_ok=True)
        c.write_sidecars(self.delivery / self.name, cues)
        lines = [f'**[{c.stamp(x["startMs"], ".")}]** {x["text"].replace(chr(10), " ")}' for x in cues]
        (self.root / 'transcript.md').write_text(
            f'# Transcrição — {self.name}\n\nASR local com correções explícitas; revisar antes de publicar.\n\n'
            + '\n\n'.join(lines) + '\n', encoding='utf-8')
        print(f'{len(cues)} legendas em {self.delivery / self.name}.srt e .vtt')

    def frame(self, video, seconds, target):
        c.run(self.runner, c.FFMPEG + ['-ss', f'{max(0, seconds):.6f}', '-i', video, '-frames:v', '1', '-vf', 'scale=960:540',
                                       target], f'quadro {target.name}')

    def preview(self, event_id=None):
        """Renderiza na resolução final só os trechos dos eventos; eles são reaproveitados no render."""
        self.prepare()
        events = [e for e in self.manifest['insertions'] + self.manifest['notes'] if event_id in (None, e['id'])]
        require(events, f'Evento não encontrado: {event_id}' if event_id else 'edit.json não tem inserções nem correções.')
        folder, images = self.root / 'qa/preview', []
        folder.mkdir(parents=True, exist_ok=True)
        for event in events:
            for i, segment in enumerate(self.timeline.segments()):
                if segment['event'] is not event and event not in segment['notes']:
                    continue
                video = self.render_segment(segment, f'prévia {event["id"]}')
                begin = self.timeline.out(segment['sourceIn'])
                a = max(0, self.timeline.out(event['sourceIn']) - begin)
                b = min(segment['frames'] / c.FPS, self.timeline.out(event['sourceOut']) - begin)
                for j, t in enumerate((a, a + .15, (a + b) / 2, b - .2, b - 1 / c.FPS)):
                    path = folder / f'{event["id"]}-{i}-{j}.jpg'
                    self.frame(video, t, path)
                    images.append((path, f'{event["id"]} {begin + t:.2f} s'))
        c.contact_sheet(images, folder / 'contact-sheet.jpg', columns=5)
        print(f'Prévia: {folder / "contact-sheet.jpg"}')

    def render_audio(self, segments, before=(), after=()):
        cuts = {x['sourceIn']: x for x in self.manifest['cuts']} | {-x['sourceOut']: x for x in self.manifest['cuts']}
        gain = self.manifest.get('audio', {}).get('gainDb', 0)
        parts = []
        for i, segment in enumerate(segments):
            seconds = segment['frames'] / c.FPS
            filters = ['aresample=48000', f'asetpts=PTS-STARTPTS,apad=whole_dur={seconds:.6f},atrim=duration={seconds:.6f}']
            if gain:
                filters.append(f'volume={gain}dB')
            # O fade de emenda é escolhido em cada corte (audioFadeMs); não há valor aplicado a todos.
            fade_in = cuts.get(-segment['sourceIn'], {}).get('audioFadeMs', 0) / 1000
            fade_out = cuts.get(segment['sourceOut'], {}).get('audioFadeMs', 0) / 1000
            if fade_in:
                filters.append(f'afade=t=in:st=0:d={fade_in}')
            if fade_out:
                filters.append(f'afade=t=out:st={seconds - fade_out:.6f}:d={fade_out}')
            part = self.work / f'audio-{i:03}.wav'
            seek = ['-ss', f'{segment["sourceIn"]:.6f}'] if segment['sourceIn'] else []
            c.run(self.runner, c.FFMPEG + seek + ['-t', f'{seconds:.6f}', '-i', self.source,
                                           '-map', '0:a:0', '-vn', '-af', ','.join(filters), '-c:a', 'pcm_s16le',
                                           '-ar', '48000', '-ac', '2', part], f'áudio {i + 1}/{len(segments)}')
            parts.append(part)
        parts = [*before, *parts, *after]
        c.write_concat(self.work / 'audio.txt', parts)
        target = self.work / 'audio.wav'
        c.run(self.runner, c.FFMPEG + ['-f', 'concat', '-safe', '0', '-i', self.work / 'audio.txt', '-c', 'copy',
                                       '-rf64', 'auto', target], 'juntar áudio')
        return self.master_audio(target), parts

    def master_audio(self, wav):
        """Normalização em duas passagens, só quando audio.targetLufs está definido."""
        audio = self.manifest.get('audio', {})
        if 'targetLufs' not in audio:
            return wav
        measured = c.loudnorm_stats(self.runner, wav)
        goal = f'loudnorm=I={audio["targetLufs"]}:TP={audio.get("truePeakDbtp", -1.5)}:LRA=11'
        values = ':'.join(f'measured_{k}={measured[v]}' for k, v in
                          (('I', 'input_i'), ('TP', 'input_tp'), ('LRA', 'input_lra'), ('thresh', 'input_thresh')))
        target = wav.with_name('audio-master.wav')
        c.run(self.runner, c.FFMPEG + ['-i', wav, '-af', f'{goal}:{values}:offset={measured["target_offset"]}:linear=true,aresample=48000',
                                       '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', target], 'normalizar volume')
        os.replace(target, wav)
        return wav

    def render(self):
        require(not self.output.exists(), f'{self.output} já existe. Aumente version em edit.json.')
        self.prepare()
        segments = self.timeline.segments()
        # Pior caso do preset (30 Mb/s): trechos novos + junção + entrega.
        pending = sum(s['frames'] for s in segments if not self.segment_path(s).exists()) / c.FPS
        intro, ending = self.brand_seconds('intro'), self.brand_seconds('endScreen')
        total = intro + self.timeline.duration + ending
        require(not ending or total >= 25, 'O YouTube só aceita tela final em vídeos de pelo menos 25 segundos.')
        c.require_free_disk(self.delivery, (pending + intro + ending + 2 * total) * 30e6 / 8 / 1024 ** 3 + 2)
        videos = [self.render_segment(s, f'vídeo {i}/{len(segments)}') for i, s in enumerate(segments, 1)]
        before = [k for k in ('intro',) if self.manifest[k]]
        after = [k for k in ('endScreen',) if self.manifest[k]]
        videos = [*map(self.brand_video, before), *videos, *map(self.brand_video, after)]
        joined, final = self.work / 'joined.mp4', self.work / 'final.mp4'
        c.join_videos(self.runner, videos, self.work / 'video.txt', joined)
        audio, parts = self.render_audio(segments, [*map(self.brand_audio, before)], [*map(self.brand_audio, after)])
        c.run(self.runner, c.FFMPEG + ['-i', joined, '-i', audio, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final], 'entrega')
        os.replace(final, self.output)
        for path in [joined, audio, *parts]:
            path.unlink()
        c.write_json(self.root / 'qa' / f'{self.name}-render.json', {
            'output': str(self.output), 'durationSeconds': total, 'introSeconds': intro, 'endScreenSeconds': ending,
            'resources': c.resources(self.runner),
            'segments': [{'sourceIn': s['sourceIn'], 'sourceOut': s['sourceOut'],
                          'outputIn': intro + self.timeline.out(s['sourceIn']), 'event': s['event'] and s['event']['id'],
                          'notes': [n['id'] for n in s['notes']]} for s in segments]})
        print(f'ENTREGUE {self.output} ({total:.2f} s)')

    def qa(self):
        require(self.output.exists(), 'Renderize antes da validação.')
        folder = self.root / 'qa' / self.name
        folder.mkdir(parents=True, exist_ok=True)
        c.export_qa(self.runner, self.output, folder / 'export.json')
        intro, ending = self.brand_seconds('intro'), self.brand_seconds('endScreen')
        body_end = intro + self.timeline.duration
        total = body_end + ending
        times = {.5: 'início', total - .5: 'fim'}
        if intro:
            times |= {intro - .05: 'intro', intro + .05: 'intro'}
        if ending:
            times |= {body_end - .05: 'tela final', body_end + 1: 'tela final'}
        for event in self.manifest['insertions'] + self.manifest['notes']:
            a, b = (intro + self.timeline.out(event[k]) for k in ('sourceIn', 'sourceOut'))
            times |= {a - .05: event['id'], a + .15: event['id'], (a + b) / 2: event['id'],
                      b - .15: event['id'], b + .05: event['id']}
        for cut in self.manifest['cuts']:
            t = intro + self.timeline.out(cut['sourceIn'])
            times |= {t - .05: f'corte {cut["id"]}', t + .05: f'corte {cut["id"]}'}
        images = []
        for i, t in enumerate(t for t in sorted(times) if 0 <= t < total):
            path = folder / f'frame-{i:03}.jpg'
            self.frame(self.output, t, path)
            images.append((path, f'{times[t]} {t:.2f} s'))
        c.contact_sheet(images, folder / 'contact-sheet.jpg', columns=5)
        c.write_json(folder / 'audio.json', {'loudness': c.measure_loudness(self.runner, self.output),
                                             'manualListening': 'pendente', 'windowsPlayer': 'pendente'})
        print(f'Validação técnica aprovada; conferir {folder / "contact-sheet.jpg"} e ouvir as emendas.')

    def clean(self):
        """Apaga somente trechos criados por este script que a versão atual não usa."""
        self.plates()
        keep = {self.segment_path(s).name for s in self.timeline.segments()}
        removed = [p for p in self.work.glob('seg-*.mp4')
                   if re.fullmatch(r'seg-[0-9a-f]{20}(\.partial)?\.mp4', p.name) and p.name not in keep]
        size = sum(p.stat().st_size for p in removed)
        for path in removed:
            path.unlink()
        print(f'{len(removed)} trecho(s) antigos removidos, {size / 1024 ** 3:.2f} GiB liberados.')


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    parser.add_argument('step', choices=['check', 'transcribe', 'plates', 'captions', 'preview', 'render', 'qa', 'clean'])
    parser.add_argument('--event', help='na prévia, somente esta inserção ou correção')
    args = parser.parse_args()
    video = Long(args.project)
    if args.step == 'check':
        extras = ''.join(f' + {name}' for key, name in (('intro', 'intro'), ('endScreen', 'tela final')) if video.manifest[key])
        print(f'edit.json válido: {len(video.timeline.segments())} trechos, {video.timeline.duration:.2f} s de saída{extras}')
        return
    if args.step != 'plates':
        require(video.source.is_file(), f'Gravação não encontrada: {video.source}')
    if args.step == 'preview':
        video.preview(args.event)
    else:
        getattr(video, args.step)()
    c.write_json(video.root / 'qa' / f'{args.step}-resources.json', c.resources(video.runner))


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError, MemoryError, RuntimeError) as error:
        sys.exit(f'ERRO: {error}')
