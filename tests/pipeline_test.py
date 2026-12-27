"""Fluxos de scripts/pipeline com mídia sintética temporária, um render por vez.

python tests/pipeline_test.py            tudo
python tests/pipeline_test.py Logic      só as regras, sem FFmpeg
"""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/pipeline'))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / 'scripts'))
import analyze  # noqa: E402
import cards  # noqa: E402
import check  # noqa: E402
import common as c  # noqa: E402
import ingest  # noqa: E402
import long  # noqa: E402
import quality  # noqa: E402
import reframe  # noqa: E402
import thumbnail  # noqa: E402
import voice  # noqa: E402
import shorts  # noqa: E402

EDIT = {
    'schemaVersion': 1, 'source': 'origem.mp4', 'sourceDuration': 12, 'output': 'teste', 'version': 1,
    'cuts': [{'id': 'pausa', 'sourceIn': 4, 'sourceOut': 5, 'reason': 'pausa', 'audioFadeMs': 12}],
    'insertions': [
        {'id': 'lateral', 'layout': 'rail', 'assets': ['capa.png'], 'label': 'CAPA', 'sourceIn': 3, 'sourceOut': 6, 'reason': 'menção'},
        {'id': 'centro', 'layout': 'center', 'assets': ['capa.png'], 'sourceIn': 8, 'sourceOut': 10, 'reason': 'menção'}],
    'notes': [{'id': 'ano', 'text': '2025*', 'sourceIn': 7, 'sourceOut': 8.5}],
}
SHORTS = {
    'schemaVersion': 1, 'workTitle': 'Yotsuba&!', 'source': 'origem.mp4', 'release': {'date': '30/12', 'time': '12h'},
    'clips': [{'id': 'teaser', 'slug': 'teaser-v1', 'sourceIn': 1, 'sourceOut': 4, 'topic': 'Tema', 'phase': 'before',
               'question': 'Pergunta?', 'title': 'Título', 'description': 'Texto', 'reels': 'Texto Reels', 'tiktok': 'Texto TikTok', 'approval': 'approved',
               'corrections': [{'match': 'mundu', 'replace': 'mundo'}]}],
}


def joined_short():
    """Dois momentos fora de ordem, uma pausa removida, uma arte que atravessa a emenda e uma correção."""
    manifest = copy.deepcopy(SHORTS)
    manifest['audio'] = {'targetLufs': -18, 'truePeakDbtp': -1.5}
    clip = manifest['clips'][0]
    del clip['sourceIn'], clip['sourceOut']
    clip.update(
        id='juntos', slug='juntos-v1', parts=[{'sourceIn': 8, 'sourceOut': 10}, {'sourceIn': 1, 'sourceOut': 5}],
        cuts=[{'id': 'pausa', 'sourceIn': 2.5, 'sourceOut': 3.5, 'reason': 'pausa'}],
        insertions=[{'id': 'capa', 'layout': 'center', 'assets': ['capa.png'], 'sourceIn': 2, 'sourceOut': 4.2, 'reason': 'menção'}],
        notes=[{'id': 'ano', 'text': '2025*', 'sourceIn': 8.5, 'sourceOut': 9.5}])
    return manifest


def word(text, start, end):
    return {'start': start, 'end': end, 'word': text}


class Logic(unittest.TestCase):
    def test_timeline_maps_events_through_cuts(self):
        timeline = long.Timeline(long.validate(copy.deepcopy(EDIT)))
        self.assertAlmostEqual(timeline.duration, 11)
        self.assertAlmostEqual(timeline.out(4.5), 4)
        self.assertAlmostEqual(timeline.out(8), 7)
        segments = timeline.segments()
        self.assertEqual(sum(s['frames'] for s in segments), 330)
        self.assertEqual([s['event'] and s['event']['id'] for s in segments],
                         [None, 'lateral', 'lateral', None, None, 'centro', 'centro', None])

    def test_center_and_notes_never_resize_the_camera(self):
        timeline = long.Timeline(long.validate(copy.deepcopy(EDIT)))
        for segment in timeline.segments():
            graph = long.segment_graph(segment, timeline)
            rail = segment['event'] and segment['event']['layout'] == 'rail'
            self.assertEqual('eval=frame' in graph, bool(rail))

    def test_invalid_manifests_explain_the_problem(self):
        def broken(change, base=EDIT, validate=long.validate):
            manifest = copy.deepcopy(base)
            change(manifest)
            with self.assertRaises(c.ManifestError):
                validate(manifest)
        broken(lambda m: m['cuts'][0].pop('reason'))
        broken(lambda m: m['cuts'][0].update(sourceOut=3))
        broken(lambda m: m['insertions'][1].update(sourceIn=5.5))
        broken(lambda m: m['insertions'][1].update(id='lateral'))
        broken(lambda m: m['insertions'][1].update(sourceOut=8.4))
        broken(lambda m: m.update(output='../fora'))
        for change in ({'introAt': 1}, {'intro': True, 'introAt': 0}, {'intro': True, 'introAt': 9}, {'chapters': [{'title': 'x', 'sourceIn': 0}]},
                       {'publishing': {'title': 'x' * 101}}, {'publishing': {'description': '#a #b #c #d #e #f'}}):
            broken(lambda m: m.update(change))
        broken(lambda m: m.pop('release'), SHORTS, shorts.validate)
        for change in ({'approval': 'sim'}, {'tiktok': 'Texto'}, {'reels': 'x' * 2201}, {'reels': '#a #b #c #d #e #f'},
                       {'parts': [{'sourceIn': 1, 'sourceOut': 2}]}, {'sourceOut': 200}):
            broken(lambda m: m['clips'][0].update(change), SHORTS, shorts.validate)
        only_youtube = copy.deepcopy(SHORTS)
        for field in ('reels', 'tiktok'):
            only_youtube['clips'][0].pop(field)
        shorts.validate(only_youtube)
        joined = joined_short()
        broken(lambda m: m['clips'][0]['insertions'][0].update(layout='rail'), joined, shorts.validate)
        broken(lambda m: m['clips'][0]['insertions'][0].update(sourceOut=5.5), joined, shorts.validate)
        broken(lambda m: m['clips'][0]['cuts'][0].pop('reason'), joined, shorts.validate)
        broken(lambda m: m['clips'][0]['cuts'][0].update(sourceIn=1, sourceOut=5), joined, shorts.validate)
        broken(lambda m: m['clips'][0]['parts'][1].update(sourceOut=8.5), joined, shorts.validate)

    def test_short_joins_moments_and_captions_stop_at_the_join(self):
        clip = shorts.validate(joined_short())['clips'][0]
        timeline = shorts.Timeline(clip)
        self.assertEqual([(x['in'], x['out'], x['begin']) for x in timeline.ranges], [(8, 10, 0), (1, 2.5, 2), (3.5, 5, 3.5)])
        self.assertAlmostEqual(timeline.duration, 5)
        self.assertEqual(timeline.span(clip['insertions'][0]), (3, 4.2))
        words = [{'text': t, 'start': a, 'end': b} for t, a, b in (
            ('depois', 1.2, 1.8), ('sai', 2.8, 3.2), ('volta', 3.6, 4.2), ('antes', 8.2, 9), ('fim', 9.2, 9.9))]
        cues = shorts.clip_captions(words, timeline, shorts.caption_font())
        self.assertEqual(' '.join(q['text'] for q in cues).split(), ['antes', 'fim', 'depois', 'volta'])
        self.assertTrue(all(q['endMs'] <= 2000 or q['startMs'] >= 2000 for q in cues))
        self.assertEqual(shorts.split_words([{'text': 'partida', 'start': 2.2, 'end': 2.9}], timeline), ['"partida" em 2.50 s'])

    def test_short_title_leaves_while_a_card_uses_its_place(self):
        manifest = joined_short()
        clip = manifest['clips'][0]
        clip['insertions'][0]['layout'] = 'full'
        clip = shorts.validate(manifest)['clips'][0]
        timeline, card = shorts.Timeline(clip), f'art-{clip["insertions"][0]["id"]}'
        states = shorts.block_states(clip, timeline)
        self.assertEqual([name for name, *_ in states], ['header', card])
        # Perto do fim, o card espera em vez de o painel sair por um instante.
        self.assertEqual((states[0][2], states[-1][2]), (states[1][1], timeline.duration + shorts.HEADER_FADE))
        same = shorts.block_layers(clip, timeline, lambda name: b'igual')
        self.assertEqual([name for name, *_ in same], ['panel.png', 'header-text.png', f'{card}-text.png', 'header-side.png'])
        self.assertEqual(len(shorts.block_layers(clip, timeline, lambda name: name)), 5)
        # Sem título: o painel só existe durante o card; o vídeo sobe antes e a legenda acompanha.
        clip['panel'] = []
        a, b = shorts.panel_spans(shorts.block_states(clip, timeline))[0]
        self.assertEqual(a, timeline.span(clip['insertions'][0])[0])
        moves = shorts.panel_moves(clip, timeline)
        self.assertEqual([(round(x, 3), round(y, 3), opens) for x, y, opens in moves], [(a - shorts.PANEL_MOVE, a, False)])
        self.assertTrue(shorts.open_at_start(clip, timeline))
        low = shorts.CAPTION_CENTER_Y + shorts.OPEN_SHIFT
        self.assertIn(f'pos(540,{low})', shorts.caption_pieces(0, 1, moves, True)[0][2])
        self.assertIn(f'move(540,{low},540,{shorts.CAPTION_CENTER_Y},', shorts.caption_pieces(a - 1, a + 1, moves, True)[0][2])
        self.assertIn(f'pos(540,{shorts.CAPTION_CENTER_Y})', shorts.caption_pieces(a + .1, a + 1, moves, True)[0][2])
        self.assertLessEqual(low + 70, cards.VERTICAL_PANEL[3])  # duas linhas acima do limite dos botões
        broken = joined_short()
        broken['clips'][0]['insertions'][0]['layout'] = 'full'
        broken['clips'][0]['panel'] = [{'id': 'titulo', 'sourceIn': 2, 'sourceOut': 4.5, 'reason': 'x'}]
        broken['clips'][0]['insertions'][0].update(sourceIn=4, sourceOut=5)
        with self.assertRaisesRegex(c.ManifestError, 'mesmo lugar'):
            shorts.validate(broken)
        self.assertEqual(clip['crop'], {'keyframes': [{'t': 0, 'x': shorts.reframe.MAX_X // 2}]})
        for crop in ('full', {'keyframes': [{'t': 0, 'x': 1100}]}):
            broken = joined_short()
            broken['clips'][0]['crop'] = crop
            with self.assertRaises(c.ManifestError):
                shorts.validate(broken)

    def test_quiet_speech_rises_without_raising_the_pauses(self):
        import wave
        import numpy as np
        rng, rate = np.random.default_rng(3), 48000
        t = np.arange(rate * 12) / rate
        voiced = (t % 3 < 2.4) * (.6 + .4 * np.sin(2 * np.pi * 4 * t))
        volume = np.where((t >= 6) & (t < 9), .03, .1)  # a terceira frase sai 10 dB mais baixa
        sound = rng.normal(size=len(t)) * (voiced * volume + .0005)

        def save(path, data, fs, channels):
            with wave.open(str(path), 'wb') as f:
                f.setparams((channels, 2, fs, 0, 'NONE', ''))
                f.writeframes(np.repeat((data * 32767).clip(-32768, 32767).astype('<i2'), channels).tobytes())
        with tempfile.TemporaryDirectory() as folder:
            mono, stereo, out = (Path(folder) / n for n in ('m.wav', 's.wav', 'o.wav'))
            save(mono, sound.reshape(-1, 3).mean(axis=1), 16000, 1)
            save(stereo, sound, rate, 2)
            info = voice.analyze(mono)
            self.assertEqual(len(info['quiet']), 1)
            self.assertTrue(5.3 < info['quiet'][0]['start'] < 6.7 and 8 < info['quiet'][0]['end'] < 9.7, info['quiet'])
            curve = voice.gain_curve(info)
            voice.apply_curve(stereo, out, curve)
            with wave.open(str(out), 'rb') as f:
                y = np.frombuffer(f.readframes(f.getnframes()), '<i4').reshape(-1, 2)[:, 0] / 2 ** 31 * 10 ** (voice.HEADROOM / 20)
        self.assertEqual(len(y), len(sound))

        def change(a, b):
            return 10 * np.log10((y[int(a * rate):int(b * rate)] ** 2).mean() / (sound[int(a * rate):int(b * rate)] ** 2).mean())
        self.assertTrue(3 < change(6.8, 7.8) < 7 and abs(change(1, 2)) < 1, (change(6.8, 7.8), change(1, 2)))
        self.assertLess(change(8.65, 8.8), 0)
        same = {'level': -20.0, 'speechSeconds': 9}
        self.assertEqual(voice.even_gains([same, {**same, 'level': -28.0}, {'level': None, 'speechSeconds': 0}]), [0.0, 8.0, 0.0])
        for audio in ({'leveling': True}, {'targetLufs': -14, 'leveling': True}, {'targetLufs': -14, 'gainDb': 2}):
            with self.assertRaises(c.ManifestError):
                voice.validate(audio, c.require)

    def test_captions_break_by_phrase(self):
        text = 'Aí ele faz uma carinha meio emburrada, aí ele responde, é que não adianta ficar se preocupando com as coisas.'
        words = [{'text': t, 'start': i * .3, 'end': i * .3 + .28} for i, t in enumerate(text.split())]
        captions = [cue['text'] for cue in shorts.build_captions(words, 60, shorts.caption_font())]
        self.assertEqual(captions[0], 'Aí ele faz uma carinha\nmeio emburrada,')
        self.assertFalse([x for x in captions if x.split()[-1] in ('é', 'que', 'se', 'não', 'com', 'as')], captions)

    def test_closing_question_fits_or_is_refused(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            for question, phase, count in (('Qual foi a sua melhor\ncompra de 2026?', None, 2),
                                           ('Você já se sentiu perdido\nna faculdade como o Hiroto?', 'after', 4)):
                shorts.make_question({}, {'id': 'a', 'question': question, 'phase': phase}, folder)
                files = sorted(folder.glob('question-*.png'))
                self.assertEqual(len(files), count)
                for file in files:
                    left, top, right, bottom = Image.open(file).getbbox()
                    self.assertTrue(left >= 149 and right <= 931 and top >= 850 and bottom <= 1190, (question, left, top, right, bottom))
            with self.assertRaises(c.ManifestError):
                shorts.make_question({}, {'id': 'a', 'question': 'pergunta comprida demais ' * 8}, folder)

    def test_quality_measures_detail_color_and_repeats(self):
        import numpy as np
        from PIL import Image, ImageFilter
        with tempfile.TemporaryDirectory() as name:
            original, copy = Path(name) / 'a.png', Path(name) / 'b.png'
            image = Image.fromarray(np.random.default_rng(1).integers(40, 200, (120, 120, 3), np.uint8))
            image.save(original)
            image.save(copy)
            self.assertEqual(quality.compare(original, copy), {'psnr': 99.0, 'sharpness': 1.0, 'color': 0.0})
            image.filter(ImageFilter.GaussianBlur(1)).save(copy)
            self.assertLess(quality.compare(original, copy)['sharpness'], quality.MIN_SHARPNESS)
            Image.eval(image, lambda v: v + 10).save(copy)
            self.assertGreater(quality.compare(original, copy)['color'], quality.MAX_COLOR)
        # Um quadro igual no meio do movimento conta; uma pausa de verdade, não.
        self.assertEqual(quality.repeated([1, 1, 0, 1, 1, 0, 0, 0, 1]), [2])

    def test_corrections_are_exact_and_can_be_limited_in_time(self):
        words = [{'start': i, 'end': i + .5, 'text': t} for i, t in enumerate(['Oi,', 'eric', 'viu', 'a', 'fazenda,', 'erica'])]
        fixed = c.apply_corrections(words, [{'match': 'eric', 'replace': 'Erick'}, {'match': 'viu a', 'replace': 'via'},
                                            {'match': 'fazenda', 'replace': 'x', 'to': 1}])
        self.assertEqual([w['text'] for w in fixed], ['Oi,', 'Erick', 'via', 'fazenda,', 'erica'])

    def test_captions_keep_every_spoken_word(self):
        text = 'essa obra mostra como uma criança descobre o mundo em cada detalhe do dia a dia com muita graça'.split()
        words = [{'start': i * .4, 'end': i * .4 + .35, 'text': t} for i, t in enumerate(text)]
        for cues in (shorts.build_captions(words, 20, shorts.caption_font()), long.group_words(words)):
            self.assertEqual(' '.join(q['text'] for q in cues).split(), text)
            self.assertTrue(all(q['text'].count('\n') <= 1 and q['endMs'] > q['startMs'] for q in cues))
            self.assertTrue(all(a['endMs'] <= b['startMs'] for a, b in zip(cues, cues[1:])))

    def test_zero_length_words_stay_and_removed_speech_leaves(self):
        timeline = long.Timeline(long.validate(copy.deepcopy(EDIT)))
        words = c.tokenize([{'words': [word(' fica', 3.5, 3.5), word(' sai', 4.2, 4.6), word(' ar', 5.2, 5.4), word('-condicionado', 5.4, 6)]}])
        mapped = long.map_words(words, timeline)
        self.assertEqual([w['text'] for w in mapped], ['fica', 'ar-condicionado'])
        self.assertAlmostEqual(mapped[1]['start'], 4.2)

    def test_words_misplaced_inside_a_pause_are_not_lost(self):
        manifest = copy.deepcopy(EDIT)
        manifest['cuts'] = [{'id': 'inicio', 'sourceIn': 0, 'sourceOut': 1, 'reason': 'pausa', 'pause': True},
                            {'id': 'meio', 'sourceIn': 4, 'sourceOut': 5, 'reason': 'pausa', 'pause': True}]
        timeline = long.Timeline(long.validate(manifest))
        words = [{'text': t, 'start': a, 'end': b} for t, a, b in (('oi', .1, .4), ('outra', 3.5, 3.9), ('por', 4.1, 4.3), ('conta', 5.1, 5.6))]
        cues = long.group_words(long.map_words(words, timeline))
        self.assertEqual(' '.join(q['text'] for q in cues).split(), ['oi', 'outra', 'por', 'conta'])

    def test_pauses_keep_breath_and_portuguese_articles_are_not_fillers(self):
        cuts = analyze.pause_cuts([(0, 4), (10, 10.9), (20, 23), (58, 60)], 60)
        self.assertEqual([(x['sourceIn'], x['sourceOut']) for x in cuts], [(0, 3.75), (20.25, 22.75), (58.25, 60)])
        def words(text):
            return [{'start': i * .3, 'end': i * .3 + .25, 'text': t} for i, t in enumerate(text.split())]
        self.assertEqual(analyze.find_retakes(words('é um mangá de um autor que fez um anime')), [])
        found = analyze.find_retakes(words('só que infelizmente a empresa só que infelizmente a loja fechou'))
        self.assertEqual([x['firstAttempt'] for x in found], ['só que infelizmente a empresa'])

    def test_slow_stretches_join_short_gestures_and_report_silence(self):
        found = analyze.slow_stretches([(0, 10), (12, 25), (40, 50), (60, 75)], [(8, 13), (24, 41)])
        self.assertEqual(found, [{'start': 0, 'end': 25, 'silence': 6}])

    def test_reframe_follows_the_book_and_ignores_quick_gestures(self):
        import numpy as np
        rng = np.random.default_rng(1)
        frames = np.full((40, 108, 192), 40, np.uint8)
        frames[:20, 20:90, 10:70] = rng.integers(0, 255, (70, 60))
        frames[20:, 20:90, 120:180] = rng.integers(0, 255, (70, 60))
        points = reframe.suggest(frames)
        self.assertLess(points[0]['x'], 60)
        self.assertGreater(points[-1]['x'], 420)
        reframe.validate(points, 'teste')
        frames[20:] = frames[0]
        frames[10] = frames[10][:, ::-1]
        self.assertEqual(len(reframe.suggest(frames)), 1)
        self.assertEqual(reframe.suggest(np.zeros((6, 108, 192), np.uint8)), [{'t': 0, 'x': reframe.MAX_X // 2}])
        self.assertEqual(reframe.position([{'t': 0, 'x': 0}, {'t': 2, 'x': 100}], 1), 50)
        self.assertEqual(reframe.position([{'t': 60, 'x': 80}, {'t': 62, 'x': 100}], 5), 80)

    def test_cards_are_transparent_and_keep_long_titles_inside(self):
        with tempfile.TemporaryDirectory() as folder:
            data = c.read_json(c.WORKSPACE / '.agents/templates/cards.example.json')
            for card in cards.validate(data):
                card.get('item', {}).pop('cover', None)
                for item in [card.get('item'), card.get('left'), *card.get('items', [])]:
                    if item:
                        item['title'] = 'Um título de mangá bastante comprido que precisa quebrar'
                image = cards.compose(card, Path(folder))
                self.assertEqual((image.size, image.getpixel((0, 0))[3]), ((1920, 1080), 0))
                left, top, right, bottom = image.getbbox()
                self.assertTrue(left >= 90 and right <= 1830 and top >= 20 and bottom <= 1060)
                # Nos Shorts, o card fica no bloco de baixo: nunca sobre o vídeo, a legenda ou os botões.
                vertical = {**card, 'format': 'vertical'}
                if 'fields' in card:
                    vertical['fields'] = card['fields'][:3]
                    with self.assertRaisesRegex(c.ManifestError, 'nome curto'):
                        cards.compose(vertical, Path(folder))
                    vertical['item'] = {**card['item'], 'title': 'Frieren e a Jornada para o Além'}
                    with self.assertRaisesRegex(c.ManifestError, 'dados longos demais'):
                        cards.compose(vertical, Path(folder))
                    vertical['fields'] = [{**f, 'label': name} for f, name in zip(vertical['fields'], ('Vol. 1', 'Editora', 'Desde'))]
                if card['type'] == 'recap':
                    # No Short, o resumo pede nomes curtos em vez de encolher até ficar ilegível.
                    with self.assertRaisesRegex(c.ManifestError, 'nomes curtos'):
                        cards.compose(vertical, Path(folder))
                    vertical['items'] = [{'title': 'Frieren e a Jornada'}] * 5
                image = cards.compose(vertical, Path(folder))
                self.assertEqual(image.size, (1080, 1920))
                left, top, right, bottom = image.getbbox()
                self.assertTrue(left >= 180 and right <= 900 and top >= 1406 and bottom <= 1632, image.getbbox())
        self.assertGreater(cards.VERTICAL_PANEL[1], shorts.CAPTION_CENTER_Y + 80)
        for broken in ({'id': 'a', 'type': 'ranking', 'item': {'title': 'x'}}, {'id': '../a', 'type': 'comparison'},
                       {'id': 'a', 'type': 'recap', 'heading': 'Top', 'items': [{'title': 'x'}] * 6}):
            with self.assertRaises(c.ManifestError):
                cards.validate({'cards': [broken]})

    def test_manga_data_needs_a_source_and_prices_show_their_month(self):
        field = {'label': 'Preço de capa', 'value': 'R$ 40,00', 'source': 'https://exemplo.com/obra', 'checkedAt': '2026-12-26'}
        self.assertEqual(cards.field_label(field), 'Preço de capa · dez/2026')
        self.assertEqual(cards.field_label({**field, 'label': 'Editora', 'value': 'Editora X'}), 'Editora')
        card = {'id': 'ficha', 'type': 'info', 'item': {'title': 'Obra', 'detail': 'Autoria', 'cover': 'capa.png'}, 'fields': [field] * 4}
        cards.validate({'cards': [card]})
        for change in ({'source': ''}, {'checkedAt': 'ontem'}, {'value': None}):
            with self.assertRaises(c.ManifestError):
                cards.validate({'cards': [{**card, 'fields': [{**field, **change}]}]})
        with self.assertRaises(c.ManifestError):
            cards.validate({'cards': [{'id': 'a', 'type': 'comparison', 'format': 'rail', 'left': {'title': 'x'}, 'right': {'title': 'y'}}]})
        with tempfile.TemporaryDirectory() as folder:
            from PIL import Image
            Image.new('RGB', (600, 900), (230, 200, 20)).save(Path(folder) / 'capa.png')
            image = cards.compose({**card, 'format': 'rail'}, Path(folder))
            self.assertTrue(image.width == cards.RAIL_ART[0] and image.height <= cards.RAIL_ART[1], image.size)
            with self.assertRaises(c.ManifestError):
                cards.compose({**card, 'format': 'rail', 'fields': [field] * 6}, Path(folder))

    def test_chapters_follow_the_delivered_video(self):
        manifest = {**copy.deepcopy(EDIT), 'sourceDuration': 90, 'intro': True, 'introAt': 7,
                    'chapters': [{'title': 'Início', 'sourceIn': 0}, {'title': 'Meio', 'sourceIn': 21}, {'title': 'Fim', 'sourceIn': 75}],
                    'publishing': {'title': 'Obra', 'description': 'Texto'}}
        with tempfile.TemporaryDirectory() as folder:
            video = long.Long.__new__(long.Long)
            video.manifest = long.validate(manifest)
            video.timeline, video.root, video.name = long.Timeline(video.manifest), Path(folder), 'obra-v1'
            video.brand_seconds = lambda key: 5.0
            self.assertEqual((video.hook, video.final(5.9), video.final(6)), (6, 5.9, 11))
            video.publishing()
            text = (Path(folder) / 'publishing.md').read_text(encoding='utf-8')
        self.assertIn('Texto\n\n0:00 Início\n0:25 Meio\n1:19 Fim\n', text)
        self.assertIn('## Comentário fixado\n\nPENDENTE', text)

    def test_thumbnail_template_is_valid_and_long_titles_shrink(self):
        from PIL import Image
        data = c.read_json(c.WORKSPACE / '.agents/templates/thumbnail.example.json')
        thumbnail.validate(data)
        with self.assertRaises(c.ManifestError):
            thumbnail.validate({**data, 'title': ['UMA LINHA']})
        with self.assertRaises(c.ManifestError):
            thumbnail.validate({**data, 'hidden': [[100, 100], [200, 100], [200, 200], [100, 200]]})
        with tempfile.TemporaryDirectory() as folder:
            photo = Path(folder) / 'foto.png'
            Image.new('RGB', (1920, 1080), (120, 160, 200)).save(photo)
            ranking = {'version': 1, 'style': 'ranking', 'photo': 'x', 'title': ['TOP 5', 'DE 2026'], 'hidden': [[640, 190], [900, 190], [900, 620], [640, 620]]}
            thumbnail.validate(ranking)
            self.assertLess(max(thumbnail.compose(ranking, photo).getpixel((660, 230))), 80)
            image = thumbnail.compose({**data, 'title': ['CHIHAYAFURU & HISTORIE', 'VOLUME 1']}, photo)
            self.assertEqual(image.size, (1280, 720))
            # Entre o texto e o fim do painel preto não pode haver letra.
            self.assertEqual(image.crop((388, 200, 400, 640)).getextrema(), ((3, 3), (4, 4), (5, 5)))
            Image.new('RGB', (1080, 1080)).save(photo)
            with self.assertRaises(c.ManifestError):
                thumbnail.compose(data, photo)

    def test_example_manifests_and_legacy_variants_are_valid(self):
        templates = ROOT / '.agents/templates'
        shorts.validate(c.read_json(templates / 'shorts.example.json'))
        long.validate(c.read_json(templates / 'edit.example.json'))
        for key, item in (('keptSegments', {'in': 0, 'out': 2}), ('cuts', {'sourceIn': 0, 'sourceOut': 2})):
            self.assertIn('1 intervalos', check.check_legacy({key: [item]}))
        with self.assertRaises(c.ManifestError):
            check.check_legacy({'removedRanges': [{'in': 5, 'out': 2}]})


class Media(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            c.make_runner(tempfile.gettempdir()).guard()
        except MemoryError:
            raise unittest.SkipTest('RAM livre abaixo de 25%: renders de teste não executados')
        cls.temp = tempfile.TemporaryDirectory(prefix='manga-atlas-pipeline-')
        base = Path(cls.temp.name).resolve() / 'mídia com espaços'
        cls.media = base / 'media'
        cls.media.mkdir(parents=True)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.addClassCleanup(os.chdir, os.getcwd())
        cls.addClassCleanup(setattr, c, 'PROJECTS', c.PROJECTS)
        c.PROJECTS = base / 'projects'
        os.environ['MA_MEDIA_ROOT'] = str(cls.media)
        cls.addClassCleanup(os.environ.pop, 'MA_MEDIA_ROOT')
        cls.source = cls.media / 'origem.mp4'
        subprocess.run([*c.FFMPEG, '-f', 'lavfi', '-i', 'color=c=0x2060A0:s=1920x1080:r=30', '-f', 'lavfi', '-i',
                        'anoisesrc=r=48000:a=0.5:seed=7:c=brown,highpass=f=120', '-t', '12', '-c:v', 'libx264', '-preset', 'ultrafast',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ac', '2', str(cls.source)], check=True)
        # No lugar da peça animada da marca, uma cor lisa: basta para conferir a emenda e a pergunta.
        (cls.media / '_marca').mkdir()
        subprocess.run([*c.FFMPEG, '-f', 'lavfi', '-i', 'color=c=0x502050:s=1080x1920:r=30', '-f', 'lavfi', '-i', 'sine=r=48000,volume=-12dB',
                        '-t', str(shorts.POST_ROLL), '-vf', c.COLOR, *c.H264, '-c:a', 'aac', '-ac', '2', str(cls.media / '_marca' / shorts.CLOSING)], check=True)

    def project(self, name, filename, manifest):
        root = c.PROJECTS / name
        (root / 'assets').mkdir(parents=True, exist_ok=True)
        c.write_json(root / filename, manifest)
        return root

    def pixel(self, video, seconds, x, y):
        out = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', str(seconds), '-i', str(video), '-frames:v', '1',
                              '-vf', f'format=rgb24,crop=2:2:{x}:{y}', '-f', 'rawvideo', '-'], check=True, capture_output=True).stdout
        return tuple(out[:3])

    def audio_lag(self, video, source_time, output_time, seconds=.4):
        """Atraso em ms, comparando decodificações completas (sem busca)."""
        import numpy as np

        def samples(path, start):
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', str(path), '-vn', '-ac', '1', '-ar', '48000',
                                  '-f', 's16le', '-'], check=True, capture_output=True).stdout
            return np.frombuffer(raw, np.int16).astype(float)[round(start * 48000):round((start + seconds) * 48000)]
        a, b = samples(self.source, source_time), samples(video, output_time)
        return (int(np.argmax(np.correlate(b, a, 'full'))) - (len(a) - 1)) / 48

    def close(self, a, b, tolerance=12):
        return all(abs(x - y) <= tolerance for x, y in zip(a, b))

    def test_long_render_revision_and_cleanup(self):
        from PIL import Image
        root = self.project('MA-TESTE-LONGO', 'edit.json', EDIT)
        Image.new('RGB', (600, 900), (230, 200, 20)).save(root / 'assets/capa.png')
        video = long.Long('MA-TESTE-LONGO')
        video.preview('centro')
        video.render()
        video.qa()
        camera = self.pixel(self.source, 1, 10, 540)
        self.assertTrue(self.close(self.pixel(video.output, 1, 10, 540), camera))
        # Lateral ativa, inclusive no quadro em que o corte divide o evento.
        for t in (3.6, 4.0, 4.4):
            self.assertFalse(self.close(self.pixel(video.output, t, 10, 540), camera), t)
        # Centro: a câmera continua em tela cheia durante entrada, permanência e saída.
        # Em 7,5 s termina a correção, que divide o trecho sem interromper a arte.
        for t in (7.45, 7.55):
            self.assertTrue(self.close(self.pixel(video.output, t, 960, 540), (230, 200, 20), 20), t)
        for t in (7.05, 7.15, 8, 8.9):
            self.assertTrue(self.close(self.pixel(video.output, t, 10, 540), camera), t)
        self.assertTrue(self.close(self.pixel(video.output, 8, 960, 540), (230, 200, 20), 20))
        self.assertTrue(self.close(self.pixel(video.output, 9.5, 960, 540), camera))
        with self.assertRaises(c.ManifestError):
            video.render()
        # Cada trecho de áudio corresponde ao mesmo instante da gravação, sem atraso acumulado.
        for start, mapped in ((1, 1), (3.2, 3.2), (5.5, 4.5), (8.5, 7.5), (11, 10)):
            self.assertLess(abs(self.audio_lag(video.output, start, mapped)), 3, start)
        # Uma revisão que muda um só evento reaproveita os demais trechos.
        revised = copy.deepcopy(EDIT)
        revised['version'] = 2
        revised['insertions'][1]['sourceOut'] = 9.5
        revised['audio'] = {'targetLufs': -18, 'truePeakDbtp': -1.5}
        self.project('MA-TESTE-LONGO', 'edit.json', revised)
        before = {p.name for p in video.work.glob('seg-*.mp4')}
        second = long.Long('MA-TESTE-LONGO')
        second.render()
        after = {p.name for p in second.work.glob('seg-*.mp4')}
        self.assertEqual(len(after - before), 3)
        self.assertAlmostEqual(c.measure_loudness(second.runner, second.output)['integratedLufs'], -18, delta=.6)
        second.clean()
        self.assertEqual(len(list(second.work.glob('seg-*.mp4'))), 8)
        self.assertTrue(video.output.exists() and second.output.exists() and self.source.exists())

    def test_long_render_adds_intro_and_end_screen(self):
        from PIL import Image
        brand = self.media / '_marca'
        brand.mkdir(exist_ok=True)
        for name, color, seconds in (('intro.mp4', 'red', 2), ('tela-final.mp4', 'green', 15)):
            subprocess.run([*c.FFMPEG, '-f', 'lavfi', '-i', f'color=c={color}:s=1920x1080:r=30', '-f', 'lavfi', '-i',
                            'sine=r=48000', '-t', str(seconds), '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt',
                            'yuv420p', '-c:a', 'aac', '-ac', '2', str(brand / name)], check=True)
        root = self.project('MA-TESTE-MARCA', 'edit.json', {**EDIT, 'intro': True, 'endScreen': True})
        Image.new('RGB', (600, 900), (230, 200, 20)).save(root / 'assets/capa.png')
        video = long.Long('MA-TESTE-MARCA')
        video.render()
        video.qa()
        camera = self.pixel(self.source, 1, 10, 540)
        self.assertTrue(self.close(self.pixel(video.output, 3, 10, 540), camera))
        self.assertGreater(self.pixel(video.output, 1, 10, 540)[0], 200)
        self.assertGreater(self.pixel(video.output, 20, 10, 540)[1], 90)
        self.assertAlmostEqual(c.read_json(root / 'qa/teste-v1-render.json')['durationSeconds'], 28, places=2)
        self.assertLess(abs(self.audio_lag(video.output, 1, 3)), 25)
        # Com introAt, o gancho abre o vídeo e a intro entra depois dele.
        self.project('MA-TESTE-MARCA', 'edit.json', {**EDIT, 'version': 2, 'intro': True, 'endScreen': True, 'introAt': 2})
        hooked = long.Long('MA-TESTE-MARCA')
        hooked.render()
        hooked.qa()
        for t, expected in ((1.9, camera), (2.1, (254, 0, 0)), (3.9, (254, 0, 0)), (4.1, camera)):
            self.assertTrue(self.close(self.pixel(hooked.output, t, 10, 540), expected, 20), t)
        self.assertLess(abs(self.audio_lag(hooked.output, 1, 1)), 25)
        self.assertLess(abs(self.audio_lag(hooked.output, 2.4, 4.4)), 25)

    def test_ingest_copies_without_touching_the_recording(self):
        before = ingest.sha256(self.source)
        with self.assertRaises(c.ManifestError):
            ingest.ingest('teste', [self.source])
        ingest.ingest('MA-20260101-TESTE', [self.source])
        report = c.read_json(c.PROJECTS / 'MA-20260101-TESTE/source-report.json')
        self.assertEqual((report['sha256'], ingest.sha256(self.source), report['width']), (before, before, 1920))
        manifest = long.validate(c.read_json(c.PROJECTS / 'MA-20260101-TESTE/edit.json'))
        self.assertAlmostEqual(manifest['sourceDuration'], 12, delta=.05)
        with self.assertRaises(c.ManifestError):
            ingest.ingest('MA-20260101-TESTE', [self.source])

    def test_ingest_joins_mixed_clips_in_order_and_in_sync(self):
        folder = self.media / 'celular com espaços'
        folder.mkdir()
        # Cada clipe tem uma cor e um bipe em 1,0 s, para conferir ordem, imagem e som.
        def clip(name, color, size, rate, seconds, sound=True, extra=()):
            audio = ['-f', 'lavfi', '-i', f"aevalsrc='if(between(t,1,1.1),0.8*sin(2*PI*1000*t),0)':s=44100:d={seconds}"] if sound else []
            subprocess.run([*c.FFMPEG, '-f', 'lavfi', '-i', f'color=c={color}:s={size}:r={rate}:d={seconds}', *audio, '-c:v', 'libx264',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-preset', 'ultrafast',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', *extra, str(folder / name)], check=True)
        clip('2 giro.mp4', '0x20A040', '1080x1920', 60, 2)
        subprocess.run([*c.FFMPEG, '-display_rotation', '90', '-i', str(folder / '2 giro.mp4'), '-c', 'copy', str(folder / 'giro.mp4')], check=True)
        os.replace(folder / 'giro.mp4', folder / '2 giro.mp4')
        clip('10 pequeno.mov', '0xC0A020', '1280x720', 25, 2.5, extra=('-ac', '1'))
        clip('1 normal.mp4', '0x2060A0', '1920x1080', '30000/1001', 2)
        clip('11 em pe.mp4', '0xA02060', '1080x1920', 30, 2, sound=False)
        (folder / 'notas.txt').write_text('x', encoding='utf-8')
        before = {p.name: ingest.sha256(p) for p in folder.iterdir()}
        names = [p.name for p in ingest.find_clips([folder])]
        self.assertEqual(names, ['1 normal.mp4', '2 giro.mp4', '10 pequeno.mov', '11 em pe.mp4'])
        project = 'MA-20260101-CLIPES'
        ingest.ingest(project, [folder], only_list=True)
        self.assertFalse((c.PROJECTS / project).exists())
        ingest.ingest(project, [folder])
        report = c.read_json(c.PROJECTS / project / 'source-report.json')
        clips = report['clips']
        self.assertEqual([x['file'] for x in clips], names)
        self.assertEqual({p.name: ingest.sha256(p) for p in folder.iterdir()}, before)
        self.assertEqual([x['sha256'] for x in clips], [before[n] for n in names])
        self.assertEqual((report['width'], report['height'], report['frameRate']), (1920, 1080, '30/1'))
        long.validate(c.read_json(c.PROJECTS / project / 'edit.json'))
        target = report['copy']
        colors = [(32, 96, 160), (32, 160, 64), (192, 160, 32), (160, 32, 96)]
        for item, color in zip(clips, colors):
            for t in (item['startSeconds'] + .01, item['endSeconds'] - .05):
                self.assertTrue(self.close(self.pixel(target, t, 960, 540), color, 8), (item['file'], t))
        # O clipe girado preenche a tela; o gravado em pé fica inteiro, com laterais escuras.
        self.assertTrue(self.close(self.pixel(target, clips[1]['startSeconds'] + 1, 10, 540), colors[1], 8))
        self.assertTrue(self.close(self.pixel(target, clips[3]['startSeconds'] + 1, 10, 540), (15, 16, 18), 8))
        self.assertTrue(any('em pé' in w for w in clips[3]['warnings']))
        import numpy as np
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', target, '-vn', '-ac', '1', '-ar', '48000', '-f', 's16le', '-'],
                             check=True, capture_output=True).stdout
        sound = np.abs(np.frombuffer(raw, np.int16).astype(float))
        for item in clips[:3]:
            start = round(item['startSeconds'] * 48000)
            beep = np.argmax(sound[start:round(item['endSeconds'] * 48000)] > 3000) / 48000
            self.assertAlmostEqual(beep, 1, delta=.005, msg=item['file'])
        self.assertLess(sound[round(clips[3]['startSeconds'] * 48000):].max(), 50)
        self.assertEqual(list((self.media / project / 'work/ingest').glob('clip-*')), [])

    def test_noisy_voice_is_cleaned_and_stays_in_sync(self):
        import wave
        import numpy as np
        rng, rate = np.random.default_rng(5), 48000
        t = np.arange(rate * 8) / rate
        sound = rng.normal(size=len(t)) * ((t % 2 < 1.4) * (.6 + .4 * np.sin(2 * np.pi * 4 * t)) * .05 + .002)
        source, target = self.media / 'ruido.wav', self.media / 'ruido-tratado.wav'
        with wave.open(str(source), 'wb') as f:
            f.setparams((2, 2, rate, 0, 'NONE', ''))
            f.writeframes(np.repeat((sound * 32767).clip(-32768, 32767).astype('<i2'), 2).tobytes())
        report = voice.treat(c.make_runner(self.media / 'logs'), source, target, voice.STANDARD)
        self.assertIn('redução leve de ruído', report['actions'])
        self.assertAlmostEqual(report['after']['integratedLufs'], voice.STANDARD['targetLufs'], delta=.5)
        self.assertLessEqual(report['after']['truePeakDbtp'], -1.4)
        with wave.open(str(target), 'rb') as f:
            result = np.frombuffer(f.readframes(f.getnframes()), '<i2')[::2].astype(float)
        self.assertEqual(len(result), len(sound))
        n = 1 << 20
        delay = int(np.argmax(np.fft.irfft(np.fft.rfft(result, n) * np.conj(np.fft.rfft(sound, n)), n)))
        self.assertLess(min(delay, n - delay), 48)

    def test_short_render_and_qa(self):
        root = self.project('MA-TESTE-SHORT', 'shorts.json', SHORTS)
        c.write_json(root / 'source/teaser.asr.json', {'parts': [[1, 4]], 'segments': [
            {'words': [word(' Descobrir', 1.1, 1.8), word(' o', 1.8, 1.9), word(' mundu', 1.9, 2.6), word(' assim.', 2.7, 3.6)]}]})
        short = shorts.Shorts('MA-TESTE-SHORT')
        clip = short.manifest['clips'][0]
        clip['approval'] = 'proposed'
        with self.assertRaises(c.ManifestError):
            short.render(clip)
        short.reframe(clip)
        clip['crop'] = {'keyframes': [{'t': 1, 'x': 0}, {'t': 3, 'x': 480}]}
        clip['approval'] = 'approved'
        short.manifest['audio'] = {'targetLufs': -20, 'truePeakDbtp': -1.5, 'limiter': True}
        short.render(clip)
        try:
            short.qa(clip)
        except c.ManifestError as error:
            self.fail(f'{error}: {c.read_json(root / "clips/teaser/qa/audio.json")}')
        report = c.read_json(root / 'clips/teaser/qa/audio.json')
        self.assertTrue(report['passed'])
        export = c.read_json(root / 'clips/teaser/qa/export.json')
        self.assertTrue(export['passed'])
        self.assertEqual(next(k for k in export['checks'] if k['check'] == 'constant_frame_cadence')['detail']['frames'], 225)
        self.assertIn('mundo', (short.delivery / 'teaser-v1.srt').read_text(encoding='utf-8'))
        checked = c.read_json(root / 'clips/teaser/qa/quality.json')
        self.assertTrue(checked['passed'] and len(checked['fidelity']) >= 1)
        self.assertIn('similarity', c.read_json(root / 'clips/teaser/qa/captions.json'))
        with self.assertRaises(c.ManifestError):
            short.render(clip)

    def test_short_with_joined_moments_art_and_volume(self):
        from PIL import Image
        root = self.project('MA-TESTE-JUNTOS', 'shorts.json', joined_short())
        Image.new('RGB', (600, 900), (230, 200, 20)).save(root / 'assets/capa.png')
        c.write_json(root / 'source/juntos.asr.json', {'parts': [[8, 10], [1, 5]], 'segments': [
            {'words': [word(' Primeiro.', 8.2, 9.5), word(' Depois', 1.2, 2), word(' disso.', 3.8, 4.8)]}]})
        short = shorts.Shorts('MA-TESTE-JUNTOS')
        clip = short.manifest['clips'][0]
        short.pauses(clip)
        short.preview(clip)
        before = {p.name: p.stat().st_mtime_ns for p in short.work(clip).glob('seg-*.mp4')}
        self.assertEqual(len(before), 3)
        short.render(clip)
        short.qa(clip)
        output = short.output(clip)
        camera = self.pixel(self.source, 1, 960, 540)
        art = (230, 200, 20)
        # A arte entra em 3,0 s e sai em 4,2 s; a emenda em 3,5 s não a interrompe.
        for t, expected in ((.2, camera), (2.8, camera), (3.4, art), (3.47, art), (3.53, art), (3.8, art), (4.4, camera)):
            self.assertTrue(self.close(self.pixel(output, t, 540, 540), expected, 20), t)
        self.assertTrue(self.close(self.pixel(output, 3.6, 20, 540), camera))
        # Embaixo do vídeo, só legenda e informação sobre fundo escuro.
        self.assertTrue(self.close(self.pixel(output, 3.6, 20, 1400), (15, 16, 18)))
        # O encerramento assume a tela, e a pergunta aparece depois da logo.
        closing = self.pixel(self.media / '_marca' / shorts.CLOSING, 1, 540, 300)
        self.assertTrue(self.close(self.pixel(output, 5.6, 540, 300), closing))
        row = [self.pixel(output, 8, x, y) for y in (1030, 1062) for x in range(300, 780, 30)]
        self.assertTrue(any(not self.close(value, closing, 40) for value in row))
        for start, mapped in ((8.5, .5), (1.5, 2.5), (4, 4)):
            self.assertLess(abs(self.audio_lag(output, start, mapped)), 3, start)
        report = c.read_json(root / 'clips/juntos/qa/audio.json')
        self.assertAlmostEqual(report['loudness']['integratedLufs'], -18, delta=.7)
        self.assertIn('## TikTok\n\nTexto TikTok', (root / 'clips/juntos/publishing.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    c.utf8_output()
    unittest.main(verbosity=2)
