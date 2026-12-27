"""Shorts 9:16 derivados do master aprovado, a partir de projects/<id>/shorts.json.

Uso: python scripts/pipeline/shorts.py <projeto> check|transcribe|pauses|reframe|audio|prepare|preview|render|qa [--clip id]
O master horizontal é somente lido. Todos os tempos são segundos do master, como em edit.json.
O render exige "approval": "approved" no corte.
"""
import argparse
import difflib
import hashlib
import json
import math
import os
import re
import shutil
import sys
import wave
from pathlib import Path

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
import analyze
import cards
import common as c
import long
import quality
import reframe
import voice
from common import require

W, H = 1080, 1920
POST_ROLL = 4.5  # duração de encerramento-short.mp4, feito por `npm run brand -- short`
CLOSING = 'encerramento-short.mp4'
QUESTION_AT = .95  # a pergunta entra depois da logo e fica até o fim
MAX_SECONDS = 180
# O vídeo ocupa dois terços do quadro e escurece até a legenda; embaixo dela, o painel de informação.
VIDEO_H = 1300
OPEN_SHIFT = 260  # sem o painel, vídeo, degradê e legenda descem até o limite de baixo
SHADE = (1110, VIDEO_H)  # o degradê só fica opaco onde o vídeo acaba; a legenda tem sombra própria
WIDE_H, WIDE_TOP = 608, 264  # "crop": "wide" mostra o quadro 16:9 inteiro
ART_BOX, ART_CENTER_Y = (820, 980), 580
NOTE_SIZE, NOTE_CENTER_Y = 50, 1060
LAYOUTS = ('center', 'full')
HEADER_FADE = .2
PANEL_MOVE = .4
PANEL_GAP = 2.5  # intervalo menor que este mantém o painel aberto
TITLE_SECONDS = 4  # sem "panel", o título aparece só na abertura
CAPTION_FADE = .12
JOIN_FADE = .01
PAUSE_SECONDS, PAUSE_BREATH = .7, .15
# Limites conservadores: valem também para quem publica por agendador.
TEXT_LIMITS = {'title': 100, 'description': 5000, 'reels': 2200, 'tiktok': 2200}
CAPTION_SIZE = 58
ASS_SIZE = 65  # o libass mede a altura da linha: 65 equivale a 58 px da Arial
CAPTION_WIDTH = 780
CAPTION_CENTER_Y = 1306
# Palavras que pedem a seguinte: uma legenda ou linha que termina nelas parte a frase.
WEAK_WORDS = set("""a o e é de do da dos das em no na nos nas num numa que pra pro para por uma um uns umas ou se com ao aos os as
não nem mas como quando onde porque eu você ele ela eles elas nós me te lhe meu minha seu sua esse essa este esta isso aquele aquela
aí muito muita mais menos tão já só ainda também nenhum nenhuma algum alguma todo toda cada foi era ser está estão tem tinha
vai vou faz fica acho sobre entre sem até""".split())
# Começar uma legenda por estas separa o complemento do que veio antes.
LINKED_START = {'de', 'do', 'da', 'dos', 'das'}


def validate(manifest):
    require(manifest.get('schemaVersion') == 1, 'schemaVersion precisa ser 1.')
    for field in ('workTitle', 'source'):
        require(isinstance(manifest.get(field), str) and manifest[field].strip(), f'Campo obrigatório: {field}')
    audio = manifest.get('audio', {})
    voice.validate(audio, require)
    clips = manifest.get('clips')
    require(isinstance(clips, list) and clips, 'Informe ao menos um corte em clips.')
    c.check_ids(clips, 'clips')
    slugs = [clip.get('slug') for clip in clips]
    require(len(set(slugs)) == len(slugs), 'slug repetido em clips.')
    for clip in clips:
        validate_clip(manifest, clip, f'corte {clip["id"]}')
    return manifest


def validate_clip(manifest, clip, label):
    for field in ('slug', 'topic', 'question', 'title', 'description'):
        require(isinstance(clip.get(field), str) and clip[field].strip(), f'{label}: campo obrigatório: {field}')
    # Os Shorts saem para o YouTube; textos de outras plataformas são opcionais.
    texts = {field: clip[field] for field in TEXT_LIMITS if field in clip}
    for field, text in texts.items():
        require(isinstance(text, str) and text.strip(), f'{label}: {field} vazio; escreva o texto ou remova o campo.')
    for field, limit in ((f, TEXT_LIMITS[f]) for f in texts):
        require(len(clip[field]) <= limit, f'{label}: {field} tem {len(clip[field])} caracteres; o limite é {limit}.')
    for name, text in (('YouTube', f'{clip["title"]} {clip["description"]}'), *((f, texts[f]) for f in ('reels', 'tiktok') if f in texts)):
        tags = {t.lower() for t in re.findall(r'#\w+', text)}
        require(len(tags) <= 5, f'{label}: {name} tem {len(tags)} hashtags; use no máximo 5.')
    captions = [text.strip() for field, text in texts.items() if field != 'title']
    require(len(set(captions)) == len(captions), f'{label}: escreva um texto próprio para cada plataforma.')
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
    panel = clip.get('panel', [])
    require(isinstance(panel, list), f'{label}: panel deve ser uma lista de momentos; use [] para não mostrar o título.')
    c.check_ids(panel, f'{label}: panel')
    for name, items in (('parts', parts), ('cuts', cuts), ('insertions', inserts), ('notes', notes), ('panel', panel)):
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
    full = [timeline.span(i) for i in inserts if i['layout'] == 'full']
    for item in panel:
        where = f'{label}: panel/{item["id"]}'
        require(item.get('reason'), f'{where}: registre em reason por que o título aparece aqui.')
        begin, end = timeline.span(item, where)
        require(end - begin >= 1.5, f'{where}: curto demais para ler ({end - begin:.2f} s).')
        require(all(end <= a or b <= begin for a, b in full), f'{where}: o título e uma ficha ou card usam o mesmo lugar.')
    for note in notes:
        where = f'{label}: notes/{note["id"]}'
        require(isinstance(note.get('text'), str) and note['text'].strip(), f'{where}: informe text.')
        begin, end = timeline.span(note, where)
        require(end - begin > 2 * CAPTION_FADE, f'{where}: curta demais para os fades.')
    crop = clip.setdefault('crop', {'keyframes': [{'t': 0, 'x': reframe.MAX_X // 2}]})
    if crop != 'wide':
        require(isinstance(crop, dict), f'{label}: crop deve ser "wide" ou ter keyframes.')
        reframe.validate(crop.get('keyframes'), label)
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


def line_cost(words, i, font):
    """Prefere quebrar depois de vírgula e evita deixar uma palavra solta depois dela."""
    unit = font.size
    cost = 3 * unit if c.bare(words[i - 1]) in WEAK_WORDS else 0
    cost += 2 * unit if words[i].lower() in LINKED_START else 0
    cost -= 5 * unit if words[i - 1].endswith((',', '.', '?', '!', ';', ':')) else 0
    cost += 4 * unit if i > 1 and words[i - 2].endswith((',', '.', '?', '!', ';', ':')) else 0
    return cost


def wrap(text, font, max_width=CAPTION_WIDTH):
    if font.getlength(text) <= max_width:
        return [text]
    words, choices = text.split(), []
    for i in range(1, len(words)):
        first, second = ' '.join(words[:i]), ' '.join(words[i:])
        a, b = font.getlength(first), font.getlength(second)
        if max(a, b) <= max_width:
            choices.append((abs(a - b) + line_cost(words, i, font), first, second))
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
            if j < n:
                # Uma pausa na fala é o melhor lugar para trocar de legenda.
                pause = min(.6, max(0, words[j]['start'] - group[-1]['end']))
                ended = last.endswith(('.', '?', '!', ',', ';', ':'))
                penalty -= 20 * pause + (8 if last.endswith(('.', '?', '!')) else 5 if ended else 0)
                penalty += 18 if c.bare(last) in WEAK_WORDS and not ended else 0
                penalty += 10 if words[j]['text'].lower() in LINKED_START else 0
                penalty += 12 if len(group) > 1 and group[-2]['text'].endswith(('.', '?', '!', ',')) else 0
            penalty += 10 if any(w['text'].endswith(('.', '?', '!')) for w in group[:-1]) else 0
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


ASS_HEADER = f'''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial,{ASS_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,150,150,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''


def caption_pieces(start, end, moves, opened=False):
    """Divide uma legenda para cada pedaço ter no máximo um movimento: (início, fim, posição em ASS)."""
    low, high = CAPTION_CENTER_Y + OPEN_SHIFT, CAPTION_CENTER_Y
    for _, b, opens in moves:
        opened = opens if b <= start else opened
    inside = [m for m in moves if m[1] > start and m[0] < end]
    edges = [start, *((a[1] + b[0]) / 2 for a, b in zip(inside, inside[1:])), end]
    pieces = []
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        y = low if opened else high
        place = f'\\pos({W // 2},{y})'
        if inside:
            m0, m1, opened = inside[i]
            place = f'\\move({W // 2},{y},{W // 2},{low if opened else high},{round((m0 - a) * 1000)},{round((m1 - a) * 1000)})'
        pieces.append((a, b, place))
    return pieces


def write_ass(path, cues, moves=(), opened=False):
    events = []
    for cue in cues:
        # Sem tarja: a sombra suave garante a leitura sobre a parte clara do degradê.
        fade = min(120, round((cue['endMs'] - cue['startMs']) / 4))
        pieces = caption_pieces(cue['startMs'] / 1000, cue['endMs'] / 1000, moves, opened)
        for i, (a, b, place) in enumerate(pieces):
            fades = f'\\fad({fade if i == 0 else 0},{fade if i == len(pieces) - 1 else 0})'
            text = f'{{\\an5{place}\\bord5\\blur6\\3a&H48&\\shad0\\b1\\fs{ASS_SIZE}\\q2{fades}}}' + cue['text'].replace('\n', r'\N')
            events.append(f'Dialogue: 0,{ass_time(a * 1000)},{ass_time(b * 1000)},Caption,,0,0,0,,{text}')
    path.write_text(ASS_HEADER + '\n'.join(events) + '\n', encoding='utf-8')


# --- Cabeçalho e encerramento ----------------------------------------------

def make_header(manifest, clip, assets, target):
    """Obra e tema no painel, com a capa quando shorts.json informa "cover"."""
    details = [(clip['topic'], cards.LABEL)]
    if clip.get('phase') == 'before':
        details.append((f'Review completa · {release_text(manifest)}', c.WHITE))
    item = {'title': ' '.join(manifest['workTitle'].split()), 'cover': manifest.get('cover')}
    cards.vertical_header(item, details, assets).save(target)


def make_shade(target, panel):
    """Degradê que leva o vídeo até o fundo escuro, e o painel de informação em outra camada."""
    from PIL import Image, ImageDraw
    start, end = SHADE
    alpha = Image.new('L', (1, H))
    for y in range(H):
        t = min(1, max(0, (y - start) / (end - start)))
        alpha.putpixel((0, y), round(255 * t * t * (3 - 2 * t)))
    image = Image.new('RGBA', (W, H), (15, 16, 18, 255))
    image.putalpha(alpha.resize((W, H)))
    image.save(target)
    image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cards.vertical_panel(ImageDraw.Draw(image))
    image.save(panel)


def split_block(folder, name):
    """Separa a capa do texto, para a capa não piscar quando só o texto muda."""
    from PIL import Image
    image = Image.open(folder / f'{name}.png').convert('RGBA')
    for part, box in (('side', (0, 0, cards.VERTICAL_SPLIT, H)), ('text', (cards.VERTICAL_SPLIT, 0, W, H))):
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        layer.paste(image.crop(box), box[:2])
        layer.save(folder / f'{name}-{part}.png')


def block_states(clip, timeline):
    """O que ocupa o painel e quando: (nome, início, fim). Fora desses momentos ele não aparece."""
    states = [(*timeline.span(i), f'art-{i["id"]}') for i in clip['insertions'] if i['layout'] == 'full']
    if 'panel' in clip:
        states += [(*timeline.span(p), 'header') for p in clip['panel']]
    else:
        first = min((a for a, *_ in states), default=timeline.duration)
        if first >= PANEL_GAP:
            states.append((0, min(TITLE_SECONDS, first), 'header'))
    states.sort()
    for i, (a, b, name) in enumerate(states):
        following = states[i + 1][0] if i + 1 < len(states) else timeline.duration
        if following - b < PANEL_GAP:  # intervalo curto demais para sair e voltar
            b = following if i + 1 < len(states) else timeline.duration + HEADER_FADE
        # No começo, já aparece pronto no primeiro quadro.
        states[i] = (name, -HEADER_FADE if i == 0 and a < PANEL_GAP / 5 else a, b)
    return states


def panel_spans(states):
    """Momentos contínuos com o painel aberto."""
    spans = []
    for _, a, b in states:
        if spans and spans[-1][1] == a:
            spans[-1] = (spans[-1][0], b)
        else:
            spans.append((a, b))
    return spans


def block_layers(clip, timeline, read=lambda name: Path(name).read_bytes()):
    """O texto sai antes de o próximo entrar; o painel e a capa igual ficam parados."""
    states = block_states(clip, timeline)
    layers, sides = [('panel.png', a, b) for a, b in panel_spans(states)], []
    for name, a, b in states:
        layers.append((f'{name}-text.png', a, b))
        side = f'{name}-side.png'
        if sides and sides[-1][2] == a and read(sides[-1][0]) == read(side):
            sides[-1] = (*sides[-1][:2], b)
        else:
            sides.append((side, a, b))
    return [(name, a, b - a, HEADER_FADE) for name, a, b in layers + sides]


def panel_moves(clip, timeline):
    """Cada mudança de altura do vídeo e da legenda: (início, fim, abre). O vídeo sobe antes de o painel
    entrar e desce depois que ele sai. Em "wide" o quadro não muda de tamanho."""
    if clip['crop'] == 'wide':
        return []
    moves = []
    for a, b in panel_spans(block_states(clip, timeline)):
        moves += [(a - PANEL_MOVE, a, False)] if a > 0 else []
        moves += [(b, b + PANEL_MOVE, True)] if b < timeline.duration else []
    return moves


def open_at_start(clip, timeline):
    if clip['crop'] == 'wide':
        return False
    return not any(a <= 0 for a, _ in panel_spans(block_states(clip, timeline)))


def openness(clip, timeline, begin):
    """Expressão do FFmpeg: 0 com o painel, 1 sem ele, com aceleração suave. t é o relógio do trecho."""
    parts = ['1' if open_at_start(clip, timeline) else '0']
    parts += [f"{'+' if opens else '-'}(0.5-0.5*cos(PI*clip((t+{begin:.4f}-({a:.4f}))/{b - a:.4f},0,1)))"
              for a, b, opens in panel_moves(clip, timeline)]
    return '(' + ''.join(parts) + ')'


def make_question(manifest, clip, folder):
    """Uma imagem por linha, para cada linha entrar em sequência. O resto do encerramento é o vídeo da marca."""
    from PIL import Image, ImageDraw
    phase, width = clip.get('phase'), 780
    rows, manual = [], clip['question'].split('\n')
    if phase:
        rows.append((f'Review completa {"· " + release_text(manifest) if phase == "before" else "no canal"}', caption_font(42), c.RED, 892))
    largest = 68 if phase else 80
    font = caption_font(largest)
    while len(manual) <= 3 and font.size > 60 and any(font.getlength(x) > width for x in manual):
        font = caption_font(font.size - 2)
    if len(manual) > 3 or any(font.getlength(x) > width for x in manual):
        font, manual = cards.wrap(' '.join(manual), largest, width, 3)
    require(font.size >= 48, f'{clip["id"]}: pergunta longa demais para o encerramento; encurte.')
    step = font.size * 1.16
    y = (1062 if phase else 1030) - step * (len(manual) - 1) / 2
    rows += [(text, font, c.WHITE, y + i * step) for i, text in enumerate(manual)]
    for old in folder.glob('question-*.png'):
        old.unlink()
    for i, (text, face, color, middle) in enumerate(rows):
        image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(image).text((W / 2, middle), text, font=face, fill=color, anchor='mm')
        image.save(folder / f'question-{i}.png')


def closing_graph(lines):
    """Último quadro do Short se dissolve no encerramento; a pergunta sobe linha a linha."""
    graph = (f'[1:v]{c.STILL},fade=t=out:st=0:d=0.3:alpha=1[last];[0:v][last]overlay=0:0:shortest=1[b0];')
    for i in range(lines):
        start = QUESTION_AT + i * .14
        graph += (f'[{i + 2}:v]{c.STILL},fade=t=in:st={start:.2f}:d=0.4:alpha=1[q{i}];'
                  f"[b{i}][q{i}]overlay=0:'36*pow(1-clip((t-{start:.2f})/0.6,0,1),3)':shortest=1[b{i + 1}];")
    return graph + f'[b{lines}]{c.COLOR}[v]'


# --- Artes e filtros --------------------------------------------------------

def art_plate(item, path, target):
    if item['layout'] == 'full':
        long.full_plate([path], '', target, (W, H))
    else:
        long.framed_art(path, ART_BOX, (W, H), ART_CENTER_Y).save(target)


def range_graph(clip, timeline, x):
    """Um trecho contínuo do master. A câmera cresce só quando o painel sai; artes, cabeçalho e legendas
    seguem o relógio do Short, então uma emenda no meio delas não reinicia o fade."""
    seconds, begin = x['frames'] / c.FPS, x['begin']
    if clip['crop'] == 'wide':
        opened = '0'
        view = f'scale={W}:{WIDE_H}:flags=lanczos,pad={W}:{H}:0:{WIDE_TOP}:color=0x0F1012,setsar=1[cam];'
    else:
        # Recorta na resolução da gravação: de um original 4K, o quadro final é reduzido, nunca ampliado.
        opened = openness(clip, timeline, begin)
        zoom = f'(1+{OPEN_SHIFT / VIDEO_H}*{opened})'
        view = (f"crop='trunc(iw*{reframe.CROP_W}/{reframe.SOURCE_W}/2)*2':ih:"
                f"x='({reframe.expression(clip['crop']['keyframes'], x['in'])})*iw/{reframe.SOURCE_W}':y=0,"
                f"scale=w='4*round({W / 4}*{zoom})':h='2*round({VIDEO_H / 2}*{zoom})':eval=frame:flags=lanczos,setsar=1[video];"
                f'color=c=0x0F1012:s={W}x{H}:r={c.FPS}[back];'
                f"[back][video]overlay=x='(W-w)/2':y=0:shortest=1[cam];")
    graph = (f'[0:v]setpts=PTS-STARTPTS,fps={c.FPS},{view}'
             f"[1:v]{c.STILL}[shade];[cam][shade]overlay=x=0:y='{OPEN_SHIFT}*{opened}':shortest=1[base];")
    layers = block_layers(clip, timeline)
    for name, items in (('art', [i for i in clip['insertions'] if i['layout'] == 'center']), ('note', clip['notes'])):
        for item in items:
            a, b = timeline.span(item)
            layers.append((f'{name}-{item["id"]}.png', a, b - a, item.get('fadeSeconds', CAPTION_FADE)))
    layers = [x for x in layers if x[1] < begin + seconds and x[1] + x[2] > begin]
    base = 'base'
    for i, (_, start, length, fade) in enumerate(layers, 2):
        graph += long.layer(i, f'l{i}', begin + 1, start + 1, length, fade)  # +1: o fade não aceita início negativo
        graph += f'[{base}][l{i}]overlay=0:0:shortest=1[o{i}];'
        base = f'o{i}'
    graph += (f'[{base}]setpts=PTS+{begin:.6f}/TB,ass=filename=captions.ass:fontsdir=../../fonts,'
              f'setpts=PTS-{begin:.6f}/TB,{c.COLOR}[v]')
    return graph, ['shade.png', *(name for name, *_ in layers)]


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
        cues = self.captions(clip)
        for problem in split_words(self.words(clip), timeline):
            print(f'  conferir: um corte pode partir a palavra {problem}')
        for item in clip['insertions']:
            path = self.root / 'assets' / item['assets'][0]
            require(path.is_file(), f'insertions/{item["id"]}: arte não encontrada: {path}')
            art_plate(item, path, folder / f'art-{item["id"]}.png')
            if item['layout'] == 'full':
                split_block(folder, f'art-{item["id"]}')
        for note in clip['notes']:
            long.note_plate(note['text'], folder / f'note-{note["id"]}.png', (W, H), NOTE_SIZE, 780, NOTE_CENTER_Y)
        make_header(self.manifest, clip, self.root / 'assets', folder / 'header.png')
        split_block(folder, 'header')
        make_shade(folder / 'shade.png', folder / 'panel.png')
        make_question(self.manifest, clip, folder)
        write_ass(folder / 'captions.ass', cues, panel_moves(clip, timeline), open_at_start(clip, timeline))
        c.write_sidecars(folder / 'captions', cues)
        fonts = self.root / 'fonts'
        fonts.mkdir(exist_ok=True)
        shutil.copy2(c.FONT_BOLD, fonts / c.FONT_BOLD.name)
        phase = {'before': f'antes da estreia ({release_text(self.manifest)})' if clip.get('phase') == 'before' else '',
                 'after': 'depois da estreia; confirmar a publicação da review antes de postar'}.get(clip.get('phase'), 'independente')
        (folder / 'publishing.md').write_text(
            f'# {clip["id"]}\n\nFase: {phase}. Nenhum upload ou agendamento realizado.\n\n'
            f'## YouTube Shorts\n\nTítulo: {clip["title"]}\n\n{clip["description"]}\n'
            + ''.join(f'\n## {name}\n\n{clip[field]}\n' for field, name in (('reels', 'Instagram Reels'), ('tiktok', 'TikTok')) if field in clip), encoding='utf-8')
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
            args = self.range_inputs(x, plates)
            partial = target.with_name(target.stem + '.partial.mp4')
            c.run(self.runner, c.FFMPEG + args + ['-filter_complex', graph, '-map', '[v]', '-an', '-frames:v',
                                                  x['frames'], *c.H264, partial], f'{clip["id"]}: trecho {i}/{len(timeline.ranges)}')
            os.replace(partial, target)
        return targets

    def range_inputs(self, x, plates):
        """Lê um pouco além do trecho; quem chama limita por quadros, para não faltar o último."""
        seconds = x['frames'] / c.FPS + .5
        args = ['-ss', f'{x["in"]:.6f}', '-t', f'{seconds:.6f}', '-i', self.source]
        for name in plates:
            args += ['-threads', '1', '-i', name]
        return args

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

    def level(self, clip, wav):
        """Com "limiter", a voz chega ao volume padrão; sem ele, o ganho é fixo.
        Devolve o ganho que falta aplicar, o arquivo de voz e o ganho total."""
        audio = self.manifest.get('audio', {})
        if not audio.get('limiter'):
            gain = self.gain(wav)
            return gain, wav, gain
        target = wav.with_name('speech-level.wav')
        report = voice.treat(self.runner, wav, target, audio)
        voice.write_report(self.folder(clip) / 'audio', report, clip['id'])
        return 0.0, target, report['gainDb']

    def audio(self, clip):
        """Analisa e trata só a voz, para ouvir antes de renderizar: voz-antes.wav e voz-depois.wav."""
        require(self.manifest.get('audio', {}).get('limiter'), 'Defina audio com targetLufs, limiter e leveling em shorts.json.')
        folder = self.folder(clip) / 'audio'
        folder.mkdir(exist_ok=True)
        wav = folder / 'speech.wav'
        self.speech_audio(clip, wav)
        _, treated, _ = self.level(clip, wav)
        os.replace(treated, folder / 'voz-depois.wav')
        os.replace(wav, folder / 'voz-antes.wav')
        print(f'{clip["id"]}: {folder / "voz.md"}')

    def frame(self, video, seconds, target):
        c.run(self.runner, c.FFMPEG + ['-ss', seconds, '-i', video, '-frames:v', '1', '-q:v', '2', target], f'quadro em {seconds:.2f} s')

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
            # O retângulo é o que sobra quando o painel sai e o vídeo cresce.
            visible = reframe.CROP_W / (1 + OPEN_SHIFT / VIDEO_H)
            x = (reframe.position(keyframes, t) + (reframe.CROP_W - visible) / 2) / 2
            ImageDraw.Draw(image).rectangle((x, 1, x + visible / 2 - 1, 538), outline=c.RED[:3], width=6)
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
        for a, b, opens in panel_moves(clip, timeline):
            times |= {(a + b) / 2: 'painel saiu' if opens else 'painel entra', b + (.1 if opens else .25): 'sem painel' if opens else 'painel'}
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
        closing = self.render_closing(clip, videos)
        for t in (.2, 1.2, 4):
            path = folder / f'closing-{t}.jpg'
            self.frame(closing, t, path)
            images.append((path, f'encerramento +{t} s'))
        c.contact_sheet(images, folder / 'contact-sheet.jpg')
        print(f'Prévia: {folder / "contact-sheet.jpg"}. O render reaproveita estes trechos.')

    def render_closing(self, clip, speech):
        folder, work = self.folder(clip), self.work(clip)
        brand, last, target = c.media_root() / '_marca' / CLOSING, work / 'last.png', work / 'closing.mp4'
        require(brand.is_file(), f'Encerramento não encontrado: {brand}. Rode npm run brand -- short.')
        c.run(self.runner, c.FFMPEG + ['-sseof', '-0.2', '-i', speech[-1], '-update', '1', last], f'{clip["id"]}: último quadro')
        lines = sorted(folder.glob('question-*.png'))
        inputs = [x for path in (last, *lines) for x in ('-threads', '1', '-i', path)]
        c.run(self.runner, c.FFMPEG + ['-threads', '1', '-i', brand, *inputs, '-filter_complex', closing_graph(len(lines)),
                                       '-map', '[v]', '-an', '-frames:v', round(POST_ROLL * c.FPS), *c.H264, target],
              f'{clip["id"]}: encerramento')
        return target

    def render(self, clip):
        require(clip['approval'] == 'approved', f'{clip["id"]} ainda não está aprovado em shorts.json.')
        output = self.output(clip)
        require(not output.exists(), f'{output} já existe. Use outro slug para uma nova versão.')
        self.delivery.mkdir(parents=True, exist_ok=True)
        c.require_free_disk(self.delivery, 3)
        if clip['crop'] != 'wide':
            quality.warn_small_source(self.runner, self.source, VIDEO_H)
        self.prepare(clip)
        folder, duration, work = self.folder(clip), Timeline(clip).duration, self.work(clip)
        speech = self.render_speech(clip)
        joined, partial, wav = (work / n for n in ('joined.mp4', 'final.mp4', 'speech.wav'))
        end = self.render_closing(clip, speech)
        c.join_videos(self.runner, [*speech, end], work / 'concat.txt', joined)
        total = duration + POST_ROLL
        self.speech_audio(clip, wav)
        gain, speech_wav, applied = self.level(clip, wav)
        c.write_json(folder / 'audio.json', {'gainDb': applied, 'limiter': speech_wav != wav})
        # A música fica sempre abaixo da voz.
        closing = c.media_root() / '_marca' / CLOSING
        music = voice.music_gain(self.runner, closing, 'short', self.manifest['audio']['targetLufs']) if speech_wav != wav else 0
        # A música da marca só começa depois da fala, com entrada e saída suaves já prontas na peça.
        audio = (f'[1:a]volume={gain}dB,apad=whole_dur={total:.6f}[speech];'
                 f'[2:a]aresample=48000,volume={music}dB,adelay={round(duration * 48000)}S:all=1[music];'
                 f'[speech][music]amix=inputs=2:normalize=0:duration=first,atrim=duration={total:.6f}[a]')
        c.run(self.runner, c.FFMPEG + ['-i', joined, '-i', speech_wav, '-vn', '-i', closing,
                                       '-filter_complex', audio, '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac',
                                       '-b:a', '320k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', partial],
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
        times |= {duration + .1: 'encerramento', duration + 1.2: 'encerramento', duration + 4: 'encerramento'}
        frames = []
        for i, t in enumerate(sorted(times)):
            path = folder / f'sample-{i:02}.jpg'
            self.frame(output, t, path)
            frames.append((path, f'{times[t]} {t:.2f} s'))
        c.contact_sheet(frames, folder / 'contact-sheet.jpg')
        self.speech_audio(clip, folder / 'reference.wav', 16000, 1, fade=0)
        audio = c.read_json(self.folder(clip) / 'audio.json')
        report = compare_audio(self.runner, duration, output, folder, audio['gainDb'], audio['limiter'])
        report.update(id=clip['id'], loudness=c.measure_loudness(self.runner, output), voice=voice.recheck(folder / 'delivery.wav', [(duration, duration + POST_ROLL)]),
                      manualListening='pendente', windowsPlayer='pendente')
        c.write_json(folder / 'audio.json', report)
        self.check_quality(clip, output, folder)
        self.check_speech(clip, folder)
        require(report['passed'], f'{clip["id"]}: o áudio não corresponde ao master; veja {folder / "audio.json"}')
        print(f'{clip["id"]}: validação técnica aprovada; conferir {folder / "contact-sheet.jpg"} e ouvir o áudio.')

    def check_quality(self, clip, output, folder):
        timeline = Timeline(clip)
        os.chdir(self.folder(clip))
        ranges, samples = timeline.ranges, []
        for i in sorted({0, len(ranges) // 2, len(ranges) - 1}):
            graph, plates = range_graph(clip, timeline, ranges[i])
            index = ranges[i]['frames'] // 2
            samples.append((f'trecho {i + 1}', self.range_inputs(ranges[i], plates), graph, index,
                            round(ranges[i]['begin'] * c.FPS) + index))
        quality.check(self.runner, output, (W, H), samples, '640:640:220:200', folder)

    def check_speech(self, clip, folder):
        """Transcreve o arquivo pronto e compara com a legenda; diferenças são para conferir de ouvido."""
        with wave.open(str(folder / 'delivery.wav'), 'rb') as source, wave.open(str(folder / 'speech.wav'), 'wb') as target:
            target.setparams(source.getparams())
            target.writeframes(source.readframes(round(Timeline(clip).duration * 16000)))
        heard = [c.bare(w['word']) for s in c.transcribe(self.runner, folder / 'speech.wav') for w in s['words']]
        written = [c.bare(w) for cue in self.captions(clip) for w in cue['text'].split()]
        match = difflib.SequenceMatcher(None, written, heard, autojunk=False)
        differences = [{'caption': ' '.join(written[a:b]), 'heard': ' '.join(heard[x:y])}
                       for tag, a, b, x, y in match.get_opcodes() if tag != 'equal']
        c.write_json(folder / 'captions.json', {'similarity': round(match.ratio(), 3), 'differences': differences})
        print(f'  legenda e fala: {match.ratio():.0%} iguais'
              + ''.join(f'\n    conferir: legenda "{x["caption"]}", ouvido "{x["heard"]}"' for x in differences))


def compare_audio(runner, duration, output, folder, expected_gain=0.0, limited=False):
    """Confere conteúdo, atraso e ganho contra a fala da gravação, e a música do encerramento abaixo da voz."""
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
    level = lambda x: round(float(20 * np.log10(max(1e-6, np.sqrt(np.mean(x ** 2))))), 1)  # noqa: E731
    speech, music = level(b), level(tail)
    return {'correlation': coefficient, 'lagMs': lag / 16, 'gainDb': gain, 'expectedGainDb': expected_gain, 'speechDb': speech, 'closingDb': music,
            # O nivelamento e o limitador mudam o ganho a cada trecho: aqui só importa ser a mesma fala, no lugar certo.
            'limiter': limited, 'passed': coefficient > (.85 if limited else .98) and abs(lag / 16) < 10
            and (limited or abs(gain - expected_gain) < .5) and -50 < music < speech + 1}


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    parser.add_argument('step', choices=['check', 'transcribe', 'pauses', 'reframe', 'audio', 'prepare', 'preview', 'render', 'qa'])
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
