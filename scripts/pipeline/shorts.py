"""Shorts 9:16 derivados do master aprovado, a partir de projects/<id>/shorts.json.

Uso: python scripts/pipeline/shorts.py <projeto> check|transcribe|reframe|prepare|preview|render|qa [--clip id]
O master horizontal é somente lido. O render exige "approval": "approved" no corte.
"""
import argparse
import math
import os
import shutil
import sys
import wave

import common as c
import reframe
from common import require

POST_ROLL = 4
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
    clips = manifest.get('clips')
    require(isinstance(clips, list) and clips, 'Informe ao menos um corte em clips.')
    c.check_ids(clips, 'clips')
    slugs = [clip.get('slug') for clip in clips]
    require(len(set(slugs)) == len(slugs), 'slug repetido em clips.')
    for clip in clips:
        label = f'corte {clip["id"]}'
        c.check_range(clip, label)
        for field in ('slug', 'topic', 'question', 'title', 'description'):
            require(isinstance(clip.get(field), str) and clip[field].strip(), f'{label}: campo obrigatório: {field}')
        require(not set(clip['slug']) & set('/\\:*?"<>|'), f'{label}: slug com caractere inválido.')
        require(clip.get('phase') in ('before', 'after', None), f'{label}: phase deve ser before, after ou null.')
        require(clip.get('approval') in ('proposed', 'approved'), f'{label}: approval deve ser proposed ou approved.')
        if clip.get('phase') == 'before':
            require((manifest.get('release') or {}).get('date'), f'{label}: phase before exige release.date aprovada.')
        if clip.get('crop'):
            reframe.validate(clip['crop'].get('keyframes'), duration_of(clip), label)
        for rule in clip.get('corrections', []):
            require(isinstance(rule.get('match'), str) and isinstance(rule.get('replace'), str),
                    f'{label}: cada correção precisa de match e replace.')
    return manifest


def release_text(manifest):
    release = manifest.get('release') or {}
    return release['date'] + (f' às {release["time"]}' if release.get('time') else '')


def duration_of(clip):
    # Arredonda ao quadro para vídeo, áudio e legendas terminarem juntos.
    return round((clip['sourceOut'] - clip['sourceIn']) * c.FPS) / c.FPS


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
        end = min(duration, group[-1]['end'] + .06)
        if i + 1 < len(groups):
            end = min(end, max(start + .04, groups[i + 1][0]['start'] - .03))
        text = '\n'.join(wrap(' '.join(w['text'] for w in group), font))
        require(end > start, f'Legenda sem duração: "{text}". Corrija o tempo na transcrição.')
        cues.append({'startMs': round(start * 1000), 'endMs': round(end * 1000), 'text': text})
    return cues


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
        left = round(reframe.position(clip['crop']['keyframes'], duration_of(clip)))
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

    def transcribe(self, clip):
        folder = self.root / 'source'
        folder.mkdir(exist_ok=True)
        wav_path = folder / f'{clip["id"]}.wav'
        c.extract_wav(self.runner, self.source, wav_path, clip['sourceIn'], duration_of(clip))
        segments = c.transcribe(self.runner, wav_path)
        c.write_json(folder / f'{clip["id"]}.asr.json', segments)
        for segment in segments:
            print(f'{segment["start"]:.2f}–{segment["end"]:.2f}: {segment["text"].strip()}')

    def captions(self, clip):
        path = self.root / 'source' / f'{clip["id"]}.asr.json'
        require(path.exists(), f'Transcreva o corte {clip["id"]} antes de preparar.')
        duration = duration_of(clip)
        words = [w for w in c.tokenize(c.read_json(path)) if w['start'] < duration]
        words = c.apply_corrections(words, c.glossary_corrections() + clip.get('corrections', []))
        return build_captions(words, duration, caption_font())

    def prepare(self, clip):
        folder = self.folder(clip)
        last = folder / 'last-source.png'
        c.run(self.runner, c.FFMPEG + ['-ss', clip['sourceIn'] + duration_of(clip) - 1 / c.FPS, '-i', self.source,
                                       '-frames:v', '1', '-vf', 'scale=1920:1080', last], f'{clip["id"]}: último quadro')
        cues = self.captions(clip)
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
            f'# {clip["id"]}\n\nTítulo: {clip["title"]}\n\n{clip["description"]}\n\nFase: {phase}. '
            'Nenhum upload ou agendamento realizado.\n', encoding='utf-8')
        print(f'{clip["id"]}: {duration_of(clip) + POST_ROLL:.2f} s, {len(cues)} legendas')

    def render_speech(self, clip, target, duration):
        # O filtro ass e o fontsdir usam caminhos relativos: evita escapar "C:" no FFmpeg.
        os.chdir(self.folder(clip))
        layout, crop = FULL_FRAME, ''
        if clip.get('crop'):
            layout = CROPPED_FRAME
            crop = (f'scale={reframe.SOURCE_W}:{reframe.SOURCE_H},crop={reframe.CROP_W}:{reframe.SOURCE_H}:'
                    f"x='{reframe.expression(clip['crop']['keyframes'])}':y=0,")
        graph = (
            f'[0:v]setpts=PTS-STARTPTS,fps={c.FPS},split=2[background][foreground];'
            '[background]scale=570:320,crop=180:320,gblur=sigma=9,format=rgb24,'
            'colorchannelmixer=rr=.22:gg=.22:bb=.22,scale=1080:1920,format=yuv420p[bg];'
            f'[foreground]{crop}scale=1080:{layout["height"]}[fg];[bg][fg]overlay=0:{layout["top"]}:shortest=1[base];'
            f'[1:v]format=rgba,fade=t=in:st=0:d=0.22:alpha=1,fade=t=out:st={max(0, duration - .22):.6f}:d=0.22:alpha=1[header];'
            f'[base][header]overlay=0:0:shortest=1,ass=filename=captions.ass:fontsdir=../../fonts,{c.COLOR}[v]')
        # Lê um pouco além do corte e limita por quadros, para não faltar o último.
        c.run(self.runner, c.FFMPEG + ['-ss', clip['sourceIn'], '-t', duration + .5, '-i', self.source,
                                       '-loop', '1', '-framerate', c.FPS, '-threads', '1', '-i', 'header.png',
                                       '-filter_complex', graph, '-map', '[v]', '-an', '-frames:v',
                                       round(duration * c.FPS), *c.H264, target], f'{clip["id"]}: fala')

    def frame(self, video, seconds, target):
        c.run(self.runner, c.FFMPEG + ['-ss', seconds, '-i', video, '-frames:v', '1', target], f'quadro em {seconds:.2f} s')

    def reframe(self, clip):
        """Propõe o recorte e desenha a janela sobre quadros reais; só vale depois de copiado para shorts.json."""
        from PIL import Image, ImageDraw
        folder, duration = self.folder(clip) / 'reframe', duration_of(clip)
        folder.mkdir(exist_ok=True)
        keyframes = reframe.suggest(reframe.sample(self.runner, self.source, clip['sourceIn'], duration, folder / 'samples.gray'))
        c.write_json(folder / 'proposal.json', {'crop': {'keyframes': keyframes}})
        images = []
        for i in range(8):
            t = duration * (i + .5) / 8
            path = folder / f'frame-{i}.jpg'
            self.frame(self.source, clip['sourceIn'] + t, path)
            with Image.open(path) as source:
                image = source.convert('RGB').resize((960, 540))
            x = reframe.position(keyframes, t) / 2
            ImageDraw.Draw(image).rectangle((x, 1, x + reframe.CROP_W / 2 - 1, 538), outline=c.RED[:3], width=6)
            image.save(path, quality=92)
            images.append((path, f'{t:.1f} s'))
        c.contact_sheet(images, folder / 'contact-sheet.jpg')
        print(f'Proposta: {folder / "proposal.json"}; conferir {folder / "contact-sheet.jpg"} antes de copiar crop para shorts.json.')

    def preview(self, clip):
        self.prepare(clip)
        folder = self.folder(clip)
        target = folder / 'preview.mp4'
        self.render_speech(clip, target, min(3.0, duration_of(clip)))
        self.frame(target, 1, folder / 'preview.png')
        print(f'Prévia: {folder / "preview.png"} e {folder / "cta.png"}')

    def render(self, clip):
        require(clip['approval'] == 'approved', f'{clip["id"]} ainda não está aprovado em shorts.json.')
        output = self.output(clip)
        require(not output.exists(), f'{output} já existe. Use outro slug para uma nova versão.')
        self.delivery.mkdir(parents=True, exist_ok=True)
        c.require_free_disk(self.delivery, 3)
        self.prepare(clip)
        folder, duration = self.folder(clip), duration_of(clip)
        work = self.delivery / 'work' / clip['id']
        work.mkdir(parents=True, exist_ok=True)
        speech, end, joined, partial = (work / n for n in ('speech.mp4', 'cta.mp4', 'joined.mp4', 'final.mp4'))
        self.render_speech(clip, speech, duration)
        c.run(self.runner, c.FFMPEG + ['-loop', '1', '-framerate', c.FPS, '-threads', '1', '-i', folder / 'cta.png',
                                       '-vf', c.COLOR, '-an', '-frames:v', POST_ROLL * c.FPS, *c.H264, end],
              f'{clip["id"]}: encerramento')
        c.join_videos(self.runner, [speech, end], work / 'concat.txt', joined)
        total = duration + POST_ROLL
        audio = (f'atrim=duration={duration:.6f},asetpts=PTS-STARTPTS,aresample=48000,apad=whole_dur={total:.6f},'
                 f'atrim=duration={total:.6f}')
        c.run(self.runner, c.FFMPEG + ['-i', joined, *(['-ss', clip['sourceIn']] if clip['sourceIn'] else []), '-t', duration, '-i', self.source,
                                       '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', audio, '-c:a', 'aac',
                                       '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', partial],
              f'{clip["id"]}: áudio e entrega')
        os.replace(partial, output)
        for suffix in ('srt', 'vtt'):
            shutil.copy2(folder / f'captions.{suffix}', self.delivery / f'{clip["slug"]}.{suffix}')
        shutil.rmtree(work)
        print(f'ENTREGUE {output}')

    def qa(self, clip):
        output, duration = self.output(clip), duration_of(clip)
        require(output.exists(), f'Renderize {clip["id"]} antes da validação.')
        folder = self.folder(clip) / 'qa'
        folder.mkdir(exist_ok=True)
        c.export_qa(self.runner, output, folder / 'export.json')
        times = [(cue['startMs'] + cue['endMs']) / 2000 for cue in self.captions(clip)]
        times += [duration - .2, duration - 1 / c.FPS, duration + .1, duration + 2]
        frames = []
        for i, t in enumerate(sorted(times)):
            path = folder / f'sample-{i:02}.jpg'
            self.frame(output, t, path)
            frames.append((path, f'{t:.2f} s'))
        c.contact_sheet(frames, folder / 'contact-sheet.jpg')
        report = compare_audio(self.runner, self.source, clip['sourceIn'], duration, output, folder)
        report.update(id=clip['id'], loudness=c.measure_loudness(self.runner, output),
                      manualListening='pendente', windowsPlayer='pendente')
        c.write_json(folder / 'audio.json', report)
        require(report['passed'], f'{clip["id"]}: o áudio não corresponde ao master; veja {folder / "audio.json"}')
        print(f'{clip["id"]}: validação técnica aprovada; conferir {folder / "contact-sheet.jpg"} e ouvir o áudio.')


def compare_audio(runner, source, start, duration, output, folder):
    """Confere conteúdo, atraso e ganho contra o master, e silêncio no encerramento."""
    import numpy as np

    def read(path):
        with wave.open(str(path), 'rb') as f:
            return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    c.extract_wav(runner, source, folder / 'reference.wav', start, duration)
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
    return {'correlation': coefficient, 'lagMs': lag / 16, 'gainDb': gain, 'ctaPeak': silence,
            'passed': coefficient > .98 and abs(lag / 16) < 10 and abs(gain) < .5 and silence < .001}


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    parser.add_argument('step', choices=['check', 'transcribe', 'reframe', 'prepare', 'preview', 'render', 'qa'])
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
