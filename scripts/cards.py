"""Gera cards de ranking, resumo, comparação e ficha do mangá em PNG transparente.

O padrão é 1920x1080; "format": "vertical" gera 1080x1920 para Shorts e "rail", só na ficha,
gera a arte da barra lateral.

Uso: python scripts/cards.py <projeto> [--card id]
Lê projects/<projeto>/cards.json e as capas de projects/<projeto>/assets.
Desenha com Pillow: uma imagem parada não justifica abrir o navegador do Remotion.
"""
import argparse
import datetime
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'pipeline'))
import common as c  # noqa: E402

W, H = 1920, 1080
VERTICAL = (1080, 1920)
W_MIDDLE = 540
# Painel de informação dos Shorts, sob a legenda; o fundo dele é fixo e só o conteúdo troca.
# A base vai até y 1640: medido no YouTube em celular, o nome do canal começa em y 1700, ou perto de 1650 com título de duas linhas.
VERTICAL_PANEL = (170, 1398, 910, 1640)
VERTICAL_BLOCK = (188, 1416, 890, 1622)  # área útil do painel
VERTICAL_THUMB = 142  # coluna da capa ou do número do ranking
VERTICAL_SPLIT = 343  # entre a capa e o texto: a capa igual não pisca quando o texto troca
VERTICAL_TITLE = 48
PANEL_VERTICAL = (27, 29, 35, 255)
LABEL = (190, 192, 200, 255)
MARGIN, PAD = 96, 40
PANEL = (7, 8, 10, 224)
YELLOW = (255, 230, 45, 255)
MONTHS = 'jan fev mar abr mai jun jul ago set out nov dez'.split()
# Espaço da arte na barra lateral; igual ao usado por rail_plate em pipeline/long.py.
RAIL_ART = (338, 700)
PRICE_DAYS = 45
IMPACT = c.FONT_BOLD.with_name('impact.ttf')


def font(size, path=c.FONT_BOLD):
    from PIL import ImageFont
    return ImageFont.truetype(str(path), size)


def is_item(item):
    return isinstance(item, dict) and isinstance(item.get('title'), str) and bool(item['title'].strip())


def is_price(field):
    return bool(re.search(r'R\$|US\$|€|¥|£', field['value']))


def is_field(field):
    """Todo dado da ficha tem origem e data de consulta: nada aparece na tela por suposição."""
    try:
        datetime.date.fromisoformat(field['checkedAt'])
        return all(isinstance(field[k], str) and field[k].strip() for k in ('label', 'value', 'source'))
    except (KeyError, TypeError, ValueError):
        return False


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
            'info': is_item(card.get('item')) and card.get('position', 1) in range(1, 100),
        }.get(kind, False)
        formats = ('horizontal', 'vertical', 'rail') if kind == 'info' else ('horizontal', 'vertical')
        c.require(card.get('format', 'horizontal') in formats, f'Card {card["id"]}: format deve ser {" ou ".join(formats)}.')
        if kind == 'info':
            fields = card.get('fields')
            c.require(isinstance(fields, list) and 1 <= len(fields) <= 6 and all(map(is_field, fields)),
                      f'Card {card["id"]}: informe de 1 a 6 fields, cada um com label, value, source e checkedAt (AAAA-MM-DD).')
            c.require(card.get('format') != 'vertical' or len(fields) <= 3, f'Card {card["id"]}: no Short cabem até 3 dados.')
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


def field_label(field):
    """Preço muda: a referência de mês aparece sempre junto dele."""
    if not is_price(field):
        return field['label']
    date = datetime.date.fromisoformat(field['checkedAt'])
    return f'{field["label"]} · {MONTHS[date.month - 1]}/{date.year}'


class Fields:
    """Grade de dados: rótulo cinza em cima, valor branco embaixo."""

    def __init__(self, fields, width, columns, value_size=34, label_size=22):
        self.column, self.columns = (width - 32 * (columns - 1)) / columns, columns
        self.cells = [(wrap(field_label(f), label_size, self.column, 1), wrap(f['value'], value_size, self.column, 1)) for f in fields]
        self.row = round(label_size * 1.3 + value_size * 1.25) + 16
        self.height = self.row * -(-len(fields) // columns) - 16

    def draw(self, draw, x, y):
        for i, ((label_font, label), (value_font, value)) in enumerate(self.cells):
            left, top = x + (i % self.columns) * (self.column + 32), y + i // self.columns * self.row
            draw.text((left, top), label[0], font=label_font, fill=c.GRAY)
            draw.text((left, top + self.row - 16), value[0], font=value_font, fill=c.WHITE, anchor='ld')


def info(card, assets):
    """Ficha no canto inferior esquerdo, com a câmera inteira por trás."""
    art, face = cover(card['item'], assets, 270, 400), font(200, IMPACT)
    number = str(card['position']) if card.get('position') else ''
    left, top, right, bottom = face.getbbox(number) if number else (0, 0, 0, 0)
    x_art = PAD + (right - left + PAD if number else 0)
    x_text = x_art + (art.width + PAD if art else 0)
    text = Block(card['item'], 46, 640, 2)
    fields = Fields(card['fields'], 640, 2)
    inner = text.height + 38 + fields.height
    height = max(art.height if art else 0, bottom - top, inner) + 2 * PAD
    x0, y0 = MARGIN, H - MARGIN - height
    image, draw = canvas((x0, y0, x0 + x_text + 640 + PAD, y0 + height))
    middle = y0 + height / 2
    if number:
        draw.text((x0 + PAD - left, middle - (bottom - top) / 2 - top), number, font=face, fill=YELLOW)
    if art:
        image.alpha_composite(art, (round(x0 + x_art), round(middle - art.height / 2)))
    y = middle - inner / 2
    text.draw(draw, x0 + x_text, y)
    rule(draw, x0 + x_text, y + text.height + 8)
    fields.draw(draw, x0 + x_text, y + text.height + 38)
    return image


def rail_info(card, assets):
    """Capa e dados empilhados; o título da barra vem de "label" na inserção."""
    from PIL import Image, ImageDraw
    width, limit = RAIL_ART
    fields = Fields(card['fields'], width, 1, 32, 21)
    room = round(limit - fields.height - 34)
    c.require(not card['item'].get('cover') or room >= 240, f'Card {card["id"]}: dados demais para a lateral; use até 5.')
    art = cover(card['item'], assets, width, room)
    top = art.height + 28 if art else 0
    image = Image.new('RGBA', (width, round(top + fields.height + 6)), (0, 0, 0, 0))
    if art:
        image.alpha_composite(art, ((width - art.width) // 2, 0))
    fields.draw(ImageDraw.Draw(image), 0, top)
    return image


def vertical_canvas():
    """Só o conteúdo; o painel escuro é desenhado uma vez, por vertical_panel, e não pisca nas trocas."""
    from PIL import Image, ImageDraw
    image = Image.new('RGBA', VERTICAL, (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def vertical_panel(draw):
    draw.rounded_rectangle(VERTICAL_PANEL, 22, fill=PANEL_VERTICAL)


def vertical_title(draw, text):
    """Título centralizado, para a comparação; devolve o centro da área de baixo."""
    x0, y0, x1, y1 = VERTICAL_BLOCK
    try:
        face, rows = wrap(text, VERTICAL_TITLE, x1 - x0, 1)
        c.require(face.size >= 34, 'use duas linhas')
    except c.ManifestError:
        face, rows = wrap(text, 34, x1 - x0, 2)
    for i, row in enumerate(rows):
        draw.text((W_MIDDLE, y0 + 28 + (i - (len(rows) - 1) / 2) * face.size * 1.12), row, font=face, fill=c.WHITE, anchor='mm')
    return (y0 + 86 + y1) / 2


def vertical_thumb(image, item, assets):
    """Capa na coluna da esquerda; devolve o começo do texto."""
    from PIL import Image, ImageDraw
    x0, y0, _, y1 = VERTICAL_BLOCK
    art = cover(item, assets, VERTICAL_THUMB, y1 - y0)
    if not art:
        return x0 + 14
    mask = Image.new('L', art.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, art.width - 1, art.height - 1), 10, fill=255)
    layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
    layer.paste(art, (round(x0 + (VERTICAL_THUMB - art.width) / 2), round((y0 + y1 - art.height) / 2)), mask)
    image.alpha_composite(layer)
    return x0 + VERTICAL_THUMB + 26


def vertical_lines(draw, x, title, details, size=64):
    """Título, traço vermelho e linhas menores, centralizados na altura do painel."""
    _, y0, x1, y1 = VERTICAL_BLOCK
    try:
        face, rows = wrap(title, size, x1 - x, 1)
        c.require(face.size >= 46, 'use duas linhas')
    except c.ManifestError:
        face, rows = wrap(title, 46, x1 - x, 2)
    lines = [(row, wrap_small(row, 38, x1 - x), color) for row, color in details]
    height = len(rows) * face.size * 1.12 + 30 + sum(f.size * 1.3 for _, f, _ in lines)
    c.require(height <= y1 - y0, f'Texto longo demais para o painel do Short: "{title}"')
    y = (y0 + y1 - height) / 2
    for row in rows:
        draw.text((x, y + face.size * .56), row, font=face, fill=c.WHITE, anchor='lm')
        y += face.size * 1.12
    rule(draw, x, y + 8)
    y += 30
    for row, small, color in lines:
        draw.text((x, y + small.size * .65), row, font=small, fill=color, anchor='lm')
        y += small.size * 1.3


def wrap_small(text, size, width):
    face, _ = wrap(text, size, width, 1)
    c.require(face.size >= 26, f'Texto longo demais para o painel do Short: "{text}"')
    return face


def vertical_header(item, details, assets):
    """Estado normal do Short: capa opcional, obra e tema."""
    image, draw = vertical_canvas()
    vertical_lines(draw, vertical_thumb(image, item, assets), item['title'], details)
    return image


def vertical_ranking(card, _assets):
    """O número ocupa o lugar da capa, em um quadro vermelho."""
    image, draw = vertical_canvas()
    x0, y0, _, y1 = VERTICAL_BLOCK
    draw.rounded_rectangle((x0, y0, x0 + VERTICAL_THUMB, y1), 12, fill=(202, 0, 36, 255))
    number = str(card['position'])
    face = next(f for f in (font(s, IMPACT) for s in range(184, 20, -4)) if f.getlength(number) <= VERTICAL_THUMB - 24)
    left, top, right, bottom = face.getbbox(number)
    draw.text((x0 + (VERTICAL_THUMB - left - right) / 2, (y0 + y1 - top - bottom) / 2), number, font=face, fill=c.WHITE)
    detail = card['item'].get('detail')
    vertical_lines(draw, x0 + VERTICAL_THUMB + 26, card['item']['title'], [(detail, LABEL)] if detail else [])
    return image


def vertical_info(card, assets):
    """Mesma família da ficha horizontal: capa, obra, autor, traço vermelho e dados, com o preço em destaque."""
    image, draw = vertical_canvas()
    _, y0, x1, y1 = VERTICAL_BLOCK
    x, item = vertical_thumb(image, card['item'], assets), card['item']
    title = f'{card["position"]}. {item["title"]}' if card.get('position') else item['title']
    face, rows = wrap(title, 46, x1 - x, 1)
    c.require(face.size >= 26, f'Card {card["id"]}: título longo demais para a ficha do Short; use o nome curto.')
    draw.text((x, y0 + 22), rows[0], font=face, fill=c.WHITE, anchor='lm')
    if item.get('detail'):
        draw.text((x, y0 + 64), item['detail'], font=wrap_small(item['detail'], 30, x1 - x), fill=LABEL, anchor='lm')
    line = y0 + (90 if item.get('detail') else 58)
    rule(draw, x, line)
    top, fields = line + 22, card['fields']
    main = next((f for f in fields if is_price(f)), fields[0])
    others = [f for f in fields if f is not main]
    width = min(330, max(236, font(29).getlength(field_label(main)))) if others else x1 - x
    label, value = wrap_small(field_label(main), 29, width), wrap_small(main['value'], 58, width)
    draw.text((x, top + 14), field_label(main), font=label, fill=LABEL, anchor='lm')
    draw.text((x, (top + 32 + y1) / 2), main['value'], font=value, fill=c.WHITE, anchor='lm')
    if others:
        middle = x + width + 20
        draw.rectangle((middle, top, middle + 2, y1), fill=(80, 83, 92, 255))
        for size in range(36, 25, -2):
            label, value = font(round(size * .8)), font(size)
            second = middle + 24 + max(label.getlength(field_label(f)) for f in others) + 18
            if max(second + value.getlength(f['value']) for f in others) <= x1:
                break
        else:
            raise c.ManifestError(f'Card {card["id"]}: dados longos demais para o Short; encurte os textos.')
        for i, field in enumerate(others):
            y = top + (y1 - top) * (i + .5) / len(others)
            draw.text((middle + 24, y), field_label(field), font=label, fill=LABEL, anchor='lm')
            draw.text((second, y), field['value'], font=value, fill=c.WHITE, anchor='lm')
    return image


def vertical_recap(card, _assets):
    """Lista numerada em duas colunas, lida de cima para baixo."""
    image, draw = vertical_canvas()
    x0, y0, x1, y1 = VERTICAL_BLOCK
    face, rows = wrap(card['heading'], 36, x1 - x0, 1)
    draw.text((W_MIDDLE, y0 + 18), rows[0], font=face, fill=c.GRAY, anchor='mm')
    y0 += 46
    lines = -(-len(card['items']) // 2)
    column, row_h = (x1 - x0 - 30) / 2, (y1 - y0) / lines
    size = next((s for s in range(32, 23, -1) if all(font(s).getlength(i['title']) <= column - 44 for i in card['items'])), None)
    c.require(size, f'Card {card["id"]}: títulos longos demais para o resumo no Short; use nomes curtos.')
    for i, item in enumerate(card['items']):
        x, middle = x0 + i // lines * (column + 30), y0 + (i % lines + .5) * row_h
        draw.text((x + 14, middle), str(i + 1), font=font(36, IMPACT), fill=c.RED, anchor='mm')
        draw.text((x + 44, middle), item['title'], font=font(size), fill=c.WHITE, anchor='lm')
    return image


def vertical_comparison(card, _assets):
    image, draw = vertical_canvas()
    x0, y0, x1, y1 = VERTICAL_BLOCK
    y = vertical_title(draw, card['heading']) if card.get('heading') else (y0 + y1) / 2
    column = (x1 - x0 - 60) / 2
    draw.rectangle((W_MIDDLE - 2, y - 40, W_MIDDLE + 2, y + 40), fill=c.RED)
    for i, side in enumerate((card['left'], card['right'])):
        x = x0 + column / 2 + i * (column + 60)
        try:
            face, rows = wrap(side['title'], 42, column, 1)
        except c.ManifestError:
            face, rows = wrap(side['title'], 30, column, 2)
        lines = [(row, face, c.WHITE) for row in rows]
        if side.get('detail'):
            small, rows = wrap(side['detail'], 28, column, 1)
            lines.append((rows[0], small, c.GRAY))
        top = y - sum(f.size * 1.2 for _, f, _ in lines) / 2
        for row, face, color in lines:
            draw.text((x, top + face.size * .6), row, font=face, fill=color, anchor='mm')
            top += face.size * 1.2
    return image


VERTICAL_CARDS = {'info': vertical_info, 'ranking': vertical_ranking, 'recap': vertical_recap, 'comparison': vertical_comparison}


def compose(card, assets):
    if card.get('format') == 'vertical':
        return VERTICAL_CARDS[card['type']](card, assets)
    if card['type'] == 'info':
        return rail_info(card, assets) if card.get('format') == 'rail' else info(card, assets)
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
        for field in card.get('fields', []):
            age = (datetime.date.today() - datetime.date.fromisoformat(field['checkedAt'])).days
            if is_price(field) and age > PRICE_DAYS:
                print(f'  conferir de novo: {field["label"]} ({field["value"]}) foi consultado há {age} dias')
    print('Use em insertions com layout "full" e assets ["card-<id>.png"]: edit.json (horizontal) ou shorts.json (vertical). Ficha "rail" usa layout "rail".')


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError) as error:
        sys.exit(f'ERRO: {error}')
