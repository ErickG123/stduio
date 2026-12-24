"""Read-only, bounded-memory technical QA for an H.264/AAC delivery.

Requires local FFmpeg/FFprobe. This cannot certify editorial choices, listening,
caption text, motion/transitions, or actual playback in a particular app.
"""
import argparse
import csv
import ctypes
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


class Memory(ctypes.Structure):
    _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [
        (n, ctypes.c_ulonglong) for n in
        ('total', 'free', 'totalPage', 'freePage', 'totalVirtual', 'freeVirtual', 'extended')]


class ProcessMemory(ctypes.Structure):
    _fields_ = [('cb', ctypes.c_ulong), ('faults', ctypes.c_ulong)] + [
        (n, ctypes.c_size_t) for n in
        ('peakWS', 'ws', 'peakPaged', 'paged', 'peakNonpaged', 'nonpaged', 'pagefile', 'peakPagefile')]


class Runner:
    def __init__(self, root, minimum_free_percent, maximum_process_mib):
        self.root = root
        self.minimum = minimum_free_percent
        self.maximum = maximum_process_mib
        self.peak_mib = 0.0
        self.low_free_gib = None
        self.commands = []

    def guard(self, process=None):
        if os.name != 'nt':
            return  # Windows watchdog is explicit in the report; no false claim elsewhere.
        m = Memory()
        m.length = ctypes.sizeof(m)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            raise OSError('Cannot inspect system RAM')
        gib = m.free / 1024**3
        self.low_free_gib = gib if self.low_free_gib is None else min(self.low_free_gib, gib)
        if m.free < m.total * self.minimum / 100:
            raise MemoryError('Available system RAM below configured threshold')
        if process:
            p = ProcessMemory()
            p.cb = ctypes.sizeof(p)
            if ctypes.windll.psapi.GetProcessMemoryInfo(
                    ctypes.c_void_p(int(process._handle)), ctypes.byref(p), p.cb):
                self.peak_mib = max(self.peak_mib, p.ws / 1024**2)
                if p.ws > self.maximum * 1024**2:
                    raise MemoryError('Process exceeded configured RAM budget')

    def run(self, args, label):
        self.guard()
        self.commands.append(args)
        out_path = self.root / f'{len(self.commands)}.out'
        err_path = self.root / f'{len(self.commands)}.err'
        with out_path.open('w', encoding='utf-8') as stdout, err_path.open('w', encoding='utf-8') as stderr:
            p = subprocess.Popen(args, stdout=stdout, stderr=stderr)
            last = time.monotonic()
            try:
                while p.poll() is None:
                    time.sleep(.1)
                    self.guard(p)
                    if time.monotonic() - last > 20:
                        print(f'{label}: running; peak child RAM {self.peak_mib:.1f} MiB', file=sys.stderr, flush=True)
                        last = time.monotonic()
            except BaseException:
                p.terminate()
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
                raise
        if p.returncode:
            with err_path.open(encoding='utf-8', errors='replace') as f:
                f.seek(max(0, err_path.stat().st_size - 4000))
                detail = f.read()
            raise RuntimeError(f'{label} failed ({p.returncode}): {detail}')
        return out_path, err_path


def main():
    # Keep JSON/status readable through Windows shells and subprocess pipes,
    # including project paths containing accents or Japanese text.
    for channel in (sys.stdout, sys.stderr):
        if hasattr(channel, 'reconfigure'):
            channel.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path)
    parser.add_argument('--fps', type=float, default=30)
    parser.add_argument('--reference-audio', type=Path)
    parser.add_argument('--segment', type=Path, action='append', default=[], help='Before concatenation: compare each video extradata')
    parser.add_argument('--decode', action='store_true', help='Decode the full delivery with -xerror')
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--min-free-percent', type=float, default=25)
    parser.add_argument('--max-process-mib', type=float, default=1024)
    args = parser.parse_args()
    if args.fps <= 0 or not 0 < args.min_free_percent < 100 or args.max_process_mib <= 0:
        parser.error('Invalid FPS or resource limit')
    report = {'video': str(args.video.resolve()), 'checks': [], 'decodeRequested': args.decode,
              'manualListening': 'not performed', 'visualReview': 'not performed',
              'windowsPlayerPlayback': 'not performed', 'memoryWatchdog': 'Windows' if os.name == 'nt' else 'unavailable'}

    def check(name, passed, detail):
        report['checks'].append({'check': name, 'passed': bool(passed), 'detail': detail})

    runner = None
    try:
        for path in [args.video, *args.segment, *([args.reference_audio] if args.reference_audio else [])]:
            if not path.is_file():
                raise FileNotFoundError(path)
        with tempfile.TemporaryDirectory(prefix='manga-atlas-qa-') as temp:
            runner = Runner(Path(temp), args.min_free_percent, args.max_process_mib)

            def probe(path, data=False):
                cmd = ['ffprobe', '-v', 'error', '-threads', '1', '-show_streams', '-show_format', '-of', 'json']
                if data:
                    cmd.append('-show_data')
                out, _ = runner.run([*cmd, str(path)], 'metadata')
                return json.loads(out.read_text(encoding='utf-8'))

            meta = probe(args.video)
            report['metadata'] = meta
            videos = [s for s in meta['streams'] if s['codec_type'] == 'video']
            audios = [s for s in meta['streams'] if s['codec_type'] == 'audio']
            check('streams', len(videos) == 1 and len(audios) >= 1, {'video': len(videos), 'audio': len(audios)})
            if not videos:
                raise ValueError('No video stream')
            video = videos[0]
            check('codec_pixels', video['codec_name'] == 'h264' and video.get('pix_fmt') == 'yuv420p',
                  {'codec': video['codec_name'], 'pixels': video.get('pix_fmt')})
            if audios:
                check('audio_codec', audios[0]['codec_name'] == 'aac', audios[0]['codec_name'])
                delta = abs(float(video.get('duration', meta['format']['duration'])) - float(audios[0].get('duration', meta['format']['duration'])))
                check('av_duration', delta <= 1 / args.fps + .002, {'differenceSeconds': delta, 'toleranceSeconds': 1 / args.fps + .002})

            ff = ['ffmpeg', '-hide_banner', '-loglevel', 'info', '-threads', '1', '-i', str(args.video)]
            _, headers = runner.run([*ff, '-map', '0:v:0', '-c:v', 'copy', '-bsf:v', 'trace_headers', '-f', 'null', os.devnull], 'all-bitstream-headers')
            fields = {}
            pattern = re.compile(r'\b(profile_idc|level_idc|chroma_format_idc|bit_depth_luma_minus8|bit_depth_chroma_minus8|colour_primaries|transfer_characteristics|matrix_coefficients)\s+\S+\s+=\s+(\d+)')
            with headers.open(encoding='utf-8', errors='replace') as f:
                for line in f:
                    found = pattern.search(line)
                    if found:
                        field, value = found.groups()
                        counts = fields.setdefault(field, {})
                        counts[value] = counts.get(value, 0) + 1
            report['bitstreamFields'] = fields
            profiles = set(fields.get('profile_idc', {}))
            levels = set(fields.get('level_idc', {}))
            check('uniform_compatible_profile', len(profiles) == 1 and profiles <= {'66', '77', '100'} and len(levels) == 1,
                  {'profiles': sorted(profiles), 'levels': sorted(levels)})
            check('uniform_pixels_color', all(len(v) == 1 for v in fields.values())
                  and set(fields.get('chroma_format_idc', {})) <= {'1'}
                  and set(fields.get('bit_depth_luma_minus8', {})) <= {'0'}
                  and set(fields.get('bit_depth_chroma_minus8', {})) <= {'0'}, fields)

            packets, _ = runner.run(['ffprobe', '-v', 'error', '-threads', '1', '-select_streams', 'v:0',
                '-show_entries', 'packet=pts_time,dts_time', '-of', 'csv=p=0', str(args.video)], 'packet-times')
            pts = []
            bad_dts = 0
            previous_dts = None
            with packets.open(encoding='utf-8') as f:
                for row in csv.reader(f):
                    if not row:
                        continue
                    pts.append(float(row[0]))
                    dts = float(row[1])
                    if previous_dts is not None and dts <= previous_dts:
                        bad_dts += 1
                    previous_dts = dts
            pts.sort()  # Packet PTS may be reordered by legitimate B frames.
            tb_num, tb_den = map(int, video['time_base'].split('/'))
            tolerance = max(.00002, 2 * tb_num / tb_den)
            bad_intervals = [(a, b) for a, b in zip(pts, pts[1:]) if abs((b-a) - 1/args.fps) > tolerance]
            check('constant_frame_cadence', bool(pts) and not bad_intervals and not bad_dts,
                  {'frames': len(pts), 'expectedFPS': args.fps, 'badIntervals': bad_intervals[:20],
                   'badIntervalCount': len(bad_intervals), 'nonIncreasingDTS': bad_dts})

            if args.segment:
                extradata = []
                for path in args.segment:
                    streams = probe(path, data=True)['streams']
                    extradata.append(next(s for s in streams if s['codec_type'] == 'video').get('extradata'))
                check('matching_segment_extradata', all(extradata) and len(set(extradata)) == 1, {'segments': [str(p) for p in args.segment]})

            if args.reference_audio:
                hashes = []
                for path in (args.reference_audio, args.video):
                    out, _ = runner.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-threads', '1', '-i', str(path),
                        '-map', '0:a:0', '-c:a', 'copy', '-f', 'hash', '-hash', 'sha256', '-'], 'copied-audio-hash')
                    hashes.append(out.read_text(encoding='utf-8').strip())
                check('unchanged_audio_packets', bool(hashes[0]) and hashes[0] == hashes[1], hashes)

            if args.decode:
                runner.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-xerror', '-threads', '1', '-i', str(args.video), '-f', 'null', os.devnull], 'full-decode')
                check('full_decode', True, 'FFmpeg -xerror completed')
    except Exception as exc:
        check('execution', False, f'{type(exc).__name__}: {exc}')
    report['passed'] = bool(report['checks']) and all(c['passed'] for c in report['checks'])
    if runner:
        report['resources'] = {'peakChildRAMMiB': round(runner.peak_mib, 2), 'minimumFreeRAMGiB': runner.low_free_gib}
        report['commands'] = runner.commands
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'passed': report['passed'], 'report': str(args.report),
                      'failedChecks': [c['check'] for c in report['checks'] if not c['passed']]}, ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
