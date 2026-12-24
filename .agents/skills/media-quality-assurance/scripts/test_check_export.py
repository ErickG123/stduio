"""Exercise delivery QA against real small H.264 regressions, one job at a time."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().with_name('check-export.py')


class ExportValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='manga-atlas-qa-')
        cls.work = Path(cls.temp.name) / 'área QA com espaços'
        cls.work.mkdir()
        for name, pixels, profile in [('good', 'yuv420p', 'baseline'), ('other', 'yuv444p', 'high444')]:
            cls.ff(['-f', 'lavfi', '-i', 'color=c=blue:s=320x180:r=30',
                    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '1',
                    '-vf', 'format=' + pixels, '-c:v', 'libx264', '-preset', 'ultrafast',
                    '-profile:v', profile, '-threads', '1', '-bf', '0', '-c:a', 'aac', str(cls.work / (name + '.mp4'))])
        concat = cls.work / 'parts.txt'
        concat.write_text(''.join(f"file '{(cls.work/(name+'.mp4')).as_posix()}'\n" for name in ('good', 'other')), encoding='utf-8')
        cls.ff(['-f', 'concat', '-safe', '0', '-i', str(concat), '-c', 'copy', str(cls.work / 'mixed.mp4')])
        cls.ff(['-i', str(cls.work/'good.mp4'), '-vf', 'select=not(eq(n\\,12))', '-fps_mode:v', 'vfr',
                '-c:v', 'libx264', '-preset', 'ultrafast', '-profile:v', 'baseline', '-threads', '1',
                '-bf', '0', '-c:a', 'copy', str(cls.work/'missing-frame.mp4')])

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @classmethod
    def ff(cls, args):
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-threads', '1',
                        '-filter_threads', '1', '-filter_complex_threads', '1', *args], check=True, capture_output=True)

    def validate(self, name, *extra):
        report = self.work / (self.id().split('.')[-1] + '.json')
        process = subprocess.run([sys.executable, str(CHECK), str(self.work/(name+'.mp4')), '--fps', '30',
                                  '--report', str(report), *map(str, extra)], capture_output=True, text=True, encoding='utf-8')
        return process.returncode, json.loads(report.read_text(encoding='utf-8'))

    def test_uniform_delivery_decode_and_copied_audio_pass(self):
        code, report = self.validate('good', '--decode', '--reference-audio', self.work/'good.mp4',
                                     '--segment', self.work/'good.mp4', '--segment', self.work/'good.mp4')
        self.assertEqual(code, 0, report)
        self.assertTrue(report['passed'])
        self.assertTrue(next(c for c in report['checks'] if c['check'] == 'full_decode')['passed'])
        self.assertEqual(report['windowsPlayerPlayback'], 'not performed')

    def test_mixed_internal_profiles_rejected_despite_initial_baseline(self):
        code, report = self.validate('mixed')
        self.assertEqual(report['metadata']['streams'][0]['profile'], 'Constrained Baseline')
        self.assertNotEqual(code, 0)
        result = next(c for c in report['checks'] if c['check'] == 'uniform_compatible_profile')
        self.assertFalse(result['passed'])
        self.assertEqual(set(result['detail']['profiles']), {'66', '244'})

    def test_missing_presentation_frame_rejected(self):
        code, report = self.validate('missing-frame')
        self.assertNotEqual(code, 0)
        result = next(c for c in report['checks'] if c['check'] == 'constant_frame_cadence')
        self.assertFalse(result['passed'])
        self.assertGreater(result['detail']['badIntervalCount'], 0)

    def test_incompatible_segment_headers_rejected_before_concat(self):
        code, report = self.validate('good', '--segment', self.work/'good.mp4', '--segment', self.work/'other.mp4')
        self.assertNotEqual(code, 0)
        self.assertFalse(next(c for c in report['checks'] if c['check'] == 'matching_segment_extradata')['passed'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
