"""Lombadas da estante da intro, montadas com o logotipo recortado da capa oficial.

Não são digitalizações das lombadas reais: cor, autor e selo seguem a edição japonesa, e o logotipo vem da capa.
Para usar uma foto de lombada verdadeira, salve-a como <mediaRoot>/_marca/capas/lombadas-reais/<obra>-<volume>.png.
"""
import os
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

WIDTH, HEIGHT = 96, 632  # o dobro do tamanho na tela
FONTS = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'

# obra: capa, recorte do logotipo (frações), o que isolar, girar, fundo, tinta, autor, selo, texto se não houver recorte
SERIES = {
    'one-piece': ('one-piece', (.02, .05, .97, .28), 'dark', True, '#EBD6A0', '#3A1D10', '尾田栄一郎', 'JUMP', None),
    'frieren': ('frieren', (.02, .03, .96, .17), 'dark', True, '#EEF3F4', '#1F5A5C', 'アベツカサ', 'SUNDAY', None),
    'apothecary-diaries': ('apothecary-diaries', (.01, .08, .29, .50), 'dark', False, '#EEF6E8', '#3B1F45', 'ねこクラゲ', 'BG', None),
    'naruto': ('naruto', (.06, .63, .98, .85), 'ink', True, '#FFFFFF', '#1A1A1A', '岸本斉史', 'JUMP', None),
    'chainsaw-man': ('chainsaw-man', None, None, True, '#E8501E', '#FFE62D', '藤本タツキ', 'JUMP', 'チェンソーマン'),
    'yuru-camp': ('yuru-camp', (.08, .0, .94, .17), 'light', True, '#1FA9BE', '#FFFFFF', 'あfろ', 'FUZ', None),
    'kagurabachi': ('kagurabachi', (.02, .05, .98, .25), 'light', True, '#BE2310', '#FFFFFF', '外薗健', 'JUMP', None),
    'demon-slayer': ('demon-slayer', None, None, True, '#14100F', '#F4F1EC', '吾峠呼世晴', 'JUMP', '鬼滅の刃'),
    'jujutsu-kaisen': ('jujutsu-kaisen', (.03, .03, .96, .20), 'dark', True, '#77B3AE', '#0E1A1C', '芥見下々', 'JUMP', None),
    'historie': ('historie', (.34, .04, .99, .17), 'light', True, '#4A6C9E', '#FFFFFF', '岩明均', 'KC', None),
    'chihayafuru': ('chihayafuru', (.40, .02, .65, .58), 'light', False, '#EE6A48', '#FFFFFF', '末次由紀', 'KC', None),
    'spy-x-family': ('spy-x-family', (.03, .02, .97, .18), 'dark', True, '#9FBBB4', '#111111', '遠藤達哉', 'JUMP+', None),
    'attack-on-titan': ('attack-on-titan', (.02, .02, .99, .18), 'dark', True, '#F4F1EA', '#111111', '諫山創', 'KC', None),
    'dragon-ball': ('dragon-ball', (.03, .09, .96, .22), 'ink', True, '#FFFFFF', '#B90822', '鳥山明', 'JUMP', None),
    'baki': ('baki', None, None, True, '#F4F1EA', '#D81E2C', '板垣恵介', 'CHAMPION', 'グラップラー刃牙'),
    'iruma-kun': ('iruma-kun', None, None, True, '#FFFFFF', '#D81E2C', '西修', 'CHAMPION', '魔入りました！入間くん'),
}


def font(size):
    return ImageFont.truetype(str(FONTS / 'YuGothB.ttc'), size)


def logo(cover, box, mode):
    """Recorta o logotipo e apaga o fundo, mantendo as cores originais."""
    art = cover.crop(tuple(round(v * (cover.width if i % 2 == 0 else cover.height)) for i, v in enumerate(box)))
    gray = art.convert('L')
    if mode == 'dark':
        alpha = gray.point(lambda v: 255 if v < 105 else max(0, (135 - v) * 8))
    elif mode == 'light':
        alpha = gray.point(lambda v: 255 if v > 225 else max(0, (v - 195) * 8))
    else:  # tudo o que não é branco
        alpha = gray.point(lambda v: 255 if v < 215 else max(0, (240 - v) * 10))
    art.putalpha(alpha)
    return art.crop(alpha.getbbox() or (0, 0, art.width, art.height))


def vertical(draw, text, top, size, color):
    """Texto japonês em pé, um caractere por linha."""
    for i, char in enumerate(text):
        # Na escrita vertical o sinal de vogal longa fica em pé.
        draw.text((WIDTH / 2, top + i * size * 1.04), '｜' if char == 'ー' else char, font=font(size), fill=color, anchor='ma')


def spine(covers, key, volume, target):
    source, box, mode, turn, background, ink, author, label, text = SERIES[key]
    image = Image.new('RGBA', (WIDTH, HEIGHT), background)
    draw = ImageDraw.Draw(image)
    cover = Image.open(next(covers.glob(f'{source}.*'))).convert('RGBA')
    if box:
        art = logo(cover, box, mode)
        if turn:
            art = art.transpose(Image.Transpose.ROTATE_270)
        scale = min((WIDTH - 12) / art.width, 356 / art.height)
        art = art.resize((round(art.width * scale), round(art.height * scale)), Image.Resampling.LANCZOS)
        image.alpha_composite(art, ((WIDTH - art.width) // 2, 34 + (356 - art.height) // 2))
    else:
        vertical(draw, text, 36, min(58, int(350 / (len(text) * 1.04))), ink)
    vertical(draw, author, 408, min(30, int(130 / (len(author) * 1.04))), ink)
    draw.text((WIDTH / 2, 566), str(volume), font=font(46), fill=ink, anchor='mm')
    draw.text((WIDTH / 2, 610), label, font=font(15 if len(label) > 6 else 20), fill=ink, anchor='mm')
    # Curvatura da lombada: luz de um lado, sombra do outro.
    shade = Image.new('L', (WIDTH, 1))
    shade.putdata([round(255 - 90 * abs((x - WIDTH * .38) / (WIDTH * .62)) ** 2.2) for x in range(WIDTH)])
    shaded = ImageChops.multiply(image.convert('RGB'), Image.merge('RGB', [shade.resize((WIDTH, HEIGHT))] * 3))
    shaded.save(target)


def build(covers, target, volumes=4):
    target.mkdir(parents=True, exist_ok=True)
    real = covers / 'lombadas-reais'
    for key in SERIES:
        for volume in range(1, volumes + 1):
            output = target / f'{key}-{volume}.png'
            photo = real / output.name
            if photo.is_file():
                Image.open(photo).convert('RGB').resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).save(output)
            else:
                spine(covers, key, volume, output)
