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


def validate(data):
    title, secondary = data.get('title'), data.get('secondary', [])
    c.require(isinstance(title, list) and len(title) in TITLE, 'title precisa de 2 ou 3 linhas.')
    c.require(isinstance(secondary, list) and len(secondary) <= 2, 'secondary aceita até 2 linhas.')
    lines = [*title, *secondary, *([data['footer']] if data.get('footer') else [])]
    c.require(all(isinstance(x, str) and x.strip() for x in lines), 'Há linha de texto vazia.')
    c.require(data.get('photo'), 'photo precisa apontar para o quadro real do vídeo.')
    c.require(isinstance(data.get('version'), int) and data['version'] > 0, 'version precisa ser 1 ou maior.')


def compose(data, photo):
    from PIL import Image, ImageDraw, ImageFont
    with Image.open(photo) as source:
        c.require(abs(source.width / source.height - W / H) < .01, 'A foto precisa ser 16:9 para não distorcer.')
        image = source.convert('RGBA').resize((W, H), Image.Resampling.LANCZOS)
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

    for text, style in zip(data['title'], TITLE[len(data['title'])]):
        line(text, style)
    draw.rectangle((LEFT, 408, LEFT + TEXT_W, 420), fill=RED)
    for text, style in zip(data.get('secondary', []), SECONDARY):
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
