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
import long  # noqa: E402
import reframe  # noqa: E402
import thumbnail  # noqa: E402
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
               'question': 'Pergunta?', 'title': 'Título', 'description': 'Texto', 'approval': 'approved',
               'corrections': [{'match': 'mundu', 'replace': 'mundo'}]}],
}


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
                         [None, 'lateral', 'lateral', None, 'centro', None])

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
        broken(lambda m: m.pop('release'), SHORTS, shorts.validate)
        broken(lambda m: m['clips'][0].update(approval='sim'), SHORTS, shorts.validate)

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
        reframe.validate(points, 20, 'teste')
        frames[20:] = frames[0]
        frames[10] = frames[10][:, ::-1]
        self.assertEqual(len(reframe.suggest(frames)), 1)
        self.assertEqual(reframe.suggest(np.zeros((6, 108, 192), np.uint8)), [{'t': 0, 'x': 240}])
        self.assertEqual(reframe.position([{'t': 0, 'x': 0}, {'t': 2, 'x': 100}], 1), 50)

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
        for broken in ({'id': 'a', 'type': 'ranking', 'item': {'title': 'x'}}, {'id': '../a', 'type': 'comparison'},
                       {'id': 'a', 'type': 'recap', 'heading': 'Top', 'items': [{'title': 'x'}] * 6}):
            with self.assertRaises(c.ManifestError):
                cards.validate({'cards': [broken]})

    def test_thumbnail_template_is_valid_and_long_titles_shrink(self):
        from PIL import Image
        data = c.read_json(c.WORKSPACE / '.agents/templates/thumbnail.example.json')
        thumbnail.validate(data)
        with self.assertRaises(c.ManifestError):
            thumbnail.validate({**data, 'title': ['UMA LINHA']})
        with tempfile.TemporaryDirectory() as folder:
            photo = Path(folder) / 'foto.png'
            Image.new('RGB', (1920, 1080), (120, 160, 200)).save(photo)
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
        self.assertEqual(len(after - before), 2)
        self.assertAlmostEqual(c.measure_loudness(second.runner, second.output)['integratedLufs'], -18, delta=.6)
        second.clean()
        self.assertEqual(len(list(second.work.glob('seg-*.mp4'))), 6)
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

    def test_short_render_and_qa(self):
        root = self.project('MA-TESTE-SHORT', 'shorts.json', SHORTS)
        c.write_json(root / 'source/teaser.asr.json',
                     [{'words': [word(' Descobrir', .1, .8), word(' o', .8, .9), word(' mundu', .9, 1.6), word(' assim.', 1.7, 2.6)]}])
        short = shorts.Shorts('MA-TESTE-SHORT')
        clip = short.manifest['clips'][0]
        clip['approval'] = 'proposed'
        with self.assertRaises(c.ManifestError):
            short.render(clip)
        short.reframe(clip)
        clip['crop'] = {'keyframes': [{'t': 0, 'x': 0}, {'t': 2, 'x': 480}]}
        clip['approval'] = 'approved'
        short.render(clip)
        try:
            short.qa(clip)
        except c.ManifestError as error:
            self.fail(f'{error}: {c.read_json(root / "clips/teaser/qa/audio.json")}')
        report = c.read_json(root / 'clips/teaser/qa/audio.json')
        self.assertTrue(report['passed'])
        export = c.read_json(root / 'clips/teaser/qa/export.json')
        self.assertTrue(export['passed'])
        self.assertEqual(next(k for k in export['checks'] if k['check'] == 'constant_frame_cadence')['detail']['frames'], 210)
        self.assertIn('mundo', (short.delivery / 'teaser-v1.srt').read_text(encoding='utf-8'))
        with self.assertRaises(c.ManifestError):
            short.render(clip)


if __name__ == '__main__':
    c.utf8_output()
    unittest.main(verbosity=2)
