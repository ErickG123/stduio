"""Gera cards de ranking, resumo e comparação em PNG transparente de 1920x1080.

Uso: python scripts/cards.py <projeto> [--card id]
Lê projects/<projeto>/cards.json e as capas de projects/<projeto>/assets.
Desenha com Pillow: uma imagem parada não justifica abrir o navegador do Remotion.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'pipeline'))
import common as c  # noqa: E402

W, H = 1920, 1080
MARGIN, PAD = 96, 40
PANEL = (7, 8, 10, 224)
YELLOW = (255, 230, 45, 255)
IMPACT = c.FONT_BOLD.with_name('impact.ttf')


def font(size, path=c.FONT_BOLD):
    from PIL import ImageFont
    return ImageFont.truetype(str(path), size)


def is_item(item):
    return isinstance(item, dict) and isinstance(item.get('title'), str) and bool(item['title'].strip())


def validate(data):
    cards = data.get('cards')
    c.require(isinstance(cards, list) and cards, 'cards.json precisa de uma lista cards.')
    c.check_ids(cards, 'cards')
    for card in cards:
        kind, items = card.get('type'), card.get('items')
        valid = {
            'ranking': isinstance(card.get('position'), int) and card['position'] > 0 and is_item(card.get('item')),
            'recap': bool(card.get('heading')) and isinstance(items, list) and 2 <= len(items) <= 5 and all(map(is_item, items)),
            'comparison': is_item(card.get('left')) and is_item(card.get('right')),
        }.get(kind, False)
        c.require(valid, f'Card {card["id"]}: campos incompletos para o tipo {kind}.')
    return cards


def wrap(text, size, width, lines):
    """Quebra por palavras e reduz a fonte até caber; nunca corta o título."""
    for current in range(size, 17, -2):
        face, rows = font(current), ['']
        for word in text.split():
            candidate = f'{rows[-1]} {word}'.strip()
            if face.getlength(candidate) <= width or not rows[-1]:
                rows[-1] = candidate
            else:
                rows.append(word)
        if len(rows) <= lines and all(face.getlength(row) <= width for row in rows):
            return face, rows
    raise c.ManifestError(f'Texto longo demais para o card: "{text}"')


class Block:
    """Título e detalhe medidos antes de desenhar."""

    def __init__(self, item, size, width, lines=3):
        self.parts = [(*wrap(item['title'], size, width, lines), c.WHITE)]
        if item.get('detail'):
            self.parts.append((*wrap(item['detail'], round(size * .62), width, 2), c.GRAY))
        self.width = max(face.getlength(row) for face, rows, _ in self.parts for row in rows)
        self.height = sum(len(rows) * face.size * 1.18 for face, rows, _ in self.parts) + 12 * (len(self.parts) - 1)

    def draw(self, draw, x, y, center=False):
        for face, rows, color in self.parts:
            for row in rows:
                draw.text((x, y), row, font=face, fill=color, anchor='ma' if center else 'la')
                y += face.size * 1.18
            y += 12


def cover(item, assets, max_w, max_h):
    from PIL import Image, ImageOps
    if not item.get('cover'):
        return None
    path = assets / item['cover']
    c.require(path.is_file(), f'Capa não encontrada: {path}')
    with Image.open(path) as source:
        return ImageOps.contain(source.convert('RGBA'), (max_w, max_h), Image.Resampling.LANCZOS)


def canvas(box):
    from PIL import Image, ImageDraw
    image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(tuple(map(round, box)), radius=18, fill=PANEL)
    return image, draw


def rule(draw, x, y):
    draw.rectangle((x, y, x + 84, y + 5), fill=c.RED)


def ranking(card, assets):
    art = cover(card['item'], assets, 260, 320)
    number, face = str(card['position']), font(230, IMPACT)
    left, top, right, bottom = face.getbbox(number)
    x_art = PAD + (right - left) + PAD
    x_text = x_art + (art.width + PAD if art else 0)
    text = Block(card['item'], 52, 1080 - x_text - PAD)
    height = max(bottom - top, art.height if art else 0, text.height + 30) + 2 * PAD
    x0, y0 = MARGIN, H - MARGIN - height
    image, draw = canvas((x0, y0, x0 + x_text + text.width + PAD, y0 + height))
    middle = y0 + height / 2
    draw.text((x0 + PAD - left, middle - (bottom - top) / 2 - top), number, font=face, fill=YELLOW)
    if art:
        image.alpha_composite(art, (round(x0 + x_art), round(middle - art.height / 2)))
    y = middle - (text.height + 30) / 2
    rule(draw, x0 + x_text, y)
    text.draw(draw, x0 + x_text, y + 30)
    return image


def columns(heading, items, assets, *, width, size, art_h, numbered):
    """Colunas iguais, com capas alinhadas pela base e textos pelo topo."""
    gap = 24
    column = (width - 2 * PAD - gap * (len(items) - 1)) / len(items)
    arts = [cover(item, assets, round(column), art_h) for item in items]
    texts = [Block(item, size, column) for item in items]
    head = wrap(heading, 56, width - 2 * PAD, 2) if heading else None
    head_h = len(head[1]) * 66 + 40 if head else 0
    number_h = 92 if numbered else 0
    tallest = max((art.height for art in arts if art), default=0)
    height = 2 * PAD + head_h + number_h + tallest + (24 if tallest else 0) + max(t.height for t in texts)
    c.require(height <= H - 40, 'Card alto demais: reduza os textos.')
    x0, y0 = (W - width) / 2, (H - height) / 2
    image, draw = canvas((x0, y0, x0 + width, y0 + height))
    y = y0 + PAD
    if head:
        for row in head[1]:
            draw.text((W / 2, y), row, font=head[0], fill=c.WHITE, anchor='ma')
            y += 66
        rule(draw, W / 2 - 42, y + 8)
        y += 40
    for i, (art, text) in enumerate(zip(arts, texts)):
        x = x0 + PAD + column / 2 + i * (column + gap)
        if numbered:
            draw.text((x, y), str(i + 1), font=font(72, IMPACT), fill=YELLOW, anchor='ma')
        if art:
            image.alpha_composite(art, (round(x - art.width / 2), round(y + number_h + tallest - art.height)))
        text.draw(draw, x, y + number_h + tallest + (24 if tallest else 0), center=True)
    return image


def compose(card, assets):
    if card['type'] == 'ranking':
        return ranking(card, assets)
    if card['type'] == 'recap':
        return columns(card['heading'], card['items'], assets, width=1728, size=32, art_h=400, numbered=True)
    return columns(card.get('heading'), [card['left'], card['right']], assets, width=1400, size=42, art_h=600, numbered=False)


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    parser.add_argument('--card')
    args = parser.parse_args()
    root = c.WORKSPACE / 'projects' / args.project
    cards = [x for x in validate(c.read_json(root / 'cards.json')) if args.card in (None, x['id'])]
    c.require(cards, f'Card não encontrado: {args.card}')
    for card in cards:
        target = root / 'assets' / f'card-{card["id"]}.png'
        partial = target.with_suffix('.partial.png')
        compose(card, root / 'assets').save(partial)
        os.replace(partial, target)
        print(f'Card: {target}')
    print('Use em edit.json com layout "full" e assets ["card-<id>.png"].')


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError) as error:
        sys.exit(f'ERRO: {error}')
