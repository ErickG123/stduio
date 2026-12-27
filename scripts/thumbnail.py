"""Monta a thumbnail horizontal no padrão aprovado do canal.

Uso: python scripts/thumbnail.py <projeto>
Lê projects/<projeto>/thumbnail.json e nunca sobrescreve uma versão existente.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'pipeline'))
import common as c  # noqa: E402

W, H = 1280, 720
WHITE, YELLOW, RED, BLACK = (250, 250, 250, 255), (255, 225, 0, 255), (230, 0, 36, 255), (3, 4, 5, 255)
LEFT, TEXT_W = 29, 357
SOLID_X, FADE_X = 400, 460
FONT = Path('C:/Windows/Fonts/impact.ttf')
LOGO = c.WORKSPACE / 'public/brand/manga-atlas-logo-circular.png'
# (y, tamanho máximo, cor) de cada linha; o texto encolhe até caber em TEXT_W.
TITLE = {2: [(205, 80, WHITE), (291, 88, YELLOW)],
         3: [(200, 60, WHITE), (266, 70, YELLOW), (342, 60, YELLOW)]}
SECONDARY = [(450, 50, WHITE), (501, 49, WHITE)]
FOOTER = (587, 43, YELLOW)
RULE_Y = 408
# "style": "ranking": poucas palavras, muito maiores, porque a foto divide a atenção entre várias capas.
RANKING_TITLE = [(188, 150, WHITE), (328, 104, YELLOW)]
RANKING_SECONDARY = [(478, 62, WHITE), (542, 62, WHITE)]
RANKING_RULE_Y = 436


def validate(data):
    title, secondary = data.get('title'), data.get('secondary', [])
    c.require(isinstance(title, list) and len(title) in TITLE, 'title precisa de 2 ou 3 linhas.')
    c.require(isinstance(secondary, list) and len(secondary) <= 2, 'secondary aceita até 2 linhas.')
    lines = [*title, *secondary, *([data['footer']] if data.get('footer') else [])]
    c.require(all(isinstance(x, str) and x.strip() for x in lines), 'Há linha de texto vazia.')
    c.require(data.get('style') in (None, 'ranking'), 'style aceita apenas ranking.')
    c.require(data.get('style') != 'ranking' or len(title) == 2 and not data.get('footer'), 'ranking usa título de 2 linhas, sem footer.')
    hidden = data.get('hidden')
    c.require(hidden is None or isinstance(hidden, list) and len(hidden) == 4 and all(
        isinstance(p, list) and len(p) == 2 and all(isinstance(n, (int, float)) for n in p) and LEFT + TEXT_W < p[0] <= W and 0 <= p[1] <= H
        for p in hidden), 'hidden precisa dos 4 cantos do livro escondido, em 1280x720: cima-esquerda, cima-direita, baixo-direita, baixo-esquerda.')
    c.require(data.get('photo'), 'photo precisa apontar para o quadro real do vídeo.')
    c.require(isinstance(data.get('version'), int) and data['version'] > 0, 'version precisa ser 1 ou maior.')


def hide_book(image, corners, text='#1'):
    """Cobre um livro da foto com uma silhueta escura de contorno vermelho: o primeiro lugar fica em segredo."""
    import math
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    k = 3
    points = [(x * k, y * k) for x, y in corners]
    big = Image.new('L', (W * k, H * k), 0)
    ImageDraw.Draw(big).polygon(points, fill=255)
    shape = big.resize((W, H), Image.Resampling.LANCZOS)
    for radius, strength in ((34, 1.5), (12, 1.5)):
        glow = Image.new('RGBA', (W, H), RED)
        glow.putalpha(shape.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(255, round(v * strength))))
        image.alpha_composite(glow)
    # Miolo quase preto, com um reflexo vermelho que sobe da base.
    shade = Image.linear_gradient('L').resize((W, H))
    body = Image.composite(Image.new('RGBA', (W, H), (74, 4, 18, 255)), Image.new('RGBA', (W, H), (9, 9, 12, 255)), shade)
    body.putalpha(shape)
    image.alpha_composite(body)
    edge = Image.new('L', big.size, 0)
    ImageDraw.Draw(edge).line([*points, points[0], points[1]], fill=255, width=6 * k, joint='curve')
    line = Image.new('RGBA', (W, H), (255, 41, 62, 255))
    line.putalpha(edge.resize((W, H), Image.Resampling.LANCZOS))
    image.alpha_composite(line)
    (x0, y0), (x1, y1) = corners[0], corners[1]
    width = math.dist(corners[0], corners[1])
    font = ImageFont.truetype(str(FONT), 400)
    box = font.getbbox(text)
    font = ImageFont.truetype(str(FONT), round(400 * width * .74 / (box[2] - box[0])))
    label = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    middle = (sum(p[0] for p in corners) / 4, sum(p[1] for p in corners) / 4)
    ImageDraw.Draw(label).text(middle, text, font=font, fill=WHITE, anchor='mm')
    image.alpha_composite(label.rotate(-math.degrees(math.atan2(y1 - y0, x1 - x0)), Image.Resampling.BICUBIC, center=middle))


def compose(data, photo):
    from PIL import Image, ImageDraw, ImageFont
    with Image.open(photo) as source:
        c.require(abs(source.width / source.height - W / H) < .01, 'A foto precisa ser 16:9 para não distorcer.')
        image = source.convert('RGBA').resize((W, H), Image.Resampling.LANCZOS)
    if data.get('hidden'):
        hide_book(image, data['hidden'])
    mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rectangle((0, 0, SOLID_X, H), fill=255)
    for x in range(SOLID_X + 1, FADE_X + 1):
        draw.line((x, 0, x, H), fill=round(255 * (FADE_X - x) / (FADE_X - SOLID_X)))
    panel = Image.new('RGBA', image.size, BLACK)
    panel.putalpha(mask)
    image.alpha_composite(panel)
    draw = ImageDraw.Draw(image)
    draw.polygon([(0, 0), (85, 0), (0, 148)], fill=RED)
    draw.polygon([(0, 588), (0, 719), (84, 719)], fill=RED)
    with Image.open(LOGO) as logo:
        image.alpha_composite(logo.convert('RGBA').resize((150, 150), Image.Resampling.LANCZOS), (LEFT, 15))
    draw = ImageDraw.Draw(image)

    def line(text, style):
        y, size, color = style
        while True:
            font = ImageFont.truetype(str(FONT), size)
            box = draw.textbbox((0, 0), text, font=font)
            if box[2] - box[0] <= TEXT_W:
                break
            size -= 1
            c.require(size >= 30, f'Texto longo demais para a thumbnail: {text}')
        draw.text((LEFT - box[0], y - box[1]), text, font=font, fill=color)

    ranking = data.get('style') == 'ranking'
    for text, style in zip(data['title'], RANKING_TITLE if ranking else TITLE[len(data['title'])]):
        line(text, style)
    rule = RANKING_RULE_Y if ranking else RULE_Y
    draw.rectangle((LEFT, rule, LEFT + TEXT_W, rule + 12), fill=RED)
    for text, style in zip(data.get('secondary', []), RANKING_SECONDARY if ranking else SECONDARY):
        line(text, style)
    if data.get('footer'):
        line(data['footer'], FOOTER)
    return image.convert('RGB')


def main():
    from PIL import Image
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    root = c.WORKSPACE / 'projects' / parser.parse_args().project
    data = c.read_json(root / 'thumbnail.json')
    validate(data)
    base = root / 'thumbnail' / f'thumbnail-v{data["version"]}'
    outputs = [Path(f'{base}{suffix}') for suffix in ('.png', '.jpg', '-320.jpg')]
    c.require(not any(p.exists() for p in outputs), f'{base.name} já existe; aumente version.')
    photo = root / data['photo']
    c.require(photo.is_file(), f'Foto não encontrada: {photo}')
    image = compose(data, photo)
    base.parent.mkdir(exist_ok=True)
    image.save(outputs[0], optimize=True)
    image.save(outputs[1], quality=95, subsampling=0, optimize=True)
    image.resize((320, 180), Image.Resampling.LANCZOS).save(outputs[2], quality=95)
    print(f'Thumbnail: {outputs[1]}. Conferir também {outputs[2].name}.')


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError) as error:
        sys.exit(f'ERRO: {error}')
