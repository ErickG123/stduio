"""Analisa uma gravação e propõe cortes, sem alterar mídia nem edit.json.

Uso: python scripts/pipeline/analyze.py <projeto> [--transcript transcript.raw.json]
Lê a gravação indicada em edit.json. Só os quadros-chave são decodificados, em 160x90.
Grava qa/analysis.json, qa/analysis.md e qa/proposed-cuts.json para revisão.
"""
import argparse
import re
import sys

import common as c
import long

PAUSE_SECONDS = 1.3
PAUSE_BREATH = .25
SLOW_SECONDS = 20
SAMPLE = (160, 90)


def find_silences(runner, wav, duration, shortest=.7):
    _, log = c.run(runner, ['ffmpeg', '-hide_banner', '-nostdin', '-threads', '1', '-i', wav, '-af', f'silencedetect=noise=-35dB:d={shortest}',
                            '-f', 'null', '-'], 'silêncios')
    text = log.read_text(encoding='utf-8', errors='replace')
    starts = [max(0.0, float(v)) for v in re.findall(r'silence_start: (-?[\d.]+)', text)]
    ends = [float(v) for v in re.findall(r'silence_end: (-?[\d.]+)', text)]
    return list(zip(starts, ends + [duration] * (len(starts) - len(ends))))


def pause_cuts(silences, duration, longest=PAUSE_SECONDS, breath=PAUSE_BREATH):
    """Encurta pausas longas mantendo respiro; início e fim preservam a primeira e a última palavra."""
    cuts = []
    for start, end in silences:
        a = 0.0 if start < .05 else start + breath
        b = duration if end > duration - .05 else end - breath
        if end - start >= longest and b - a > .2:
            cuts.append({'id': f'pausa-{len(cuts) + 1:02}', 'sourceIn': round(a, 3), 'sourceOut': round(b, 3),
                         'reason': f'Pausa de {end - start:.2f} s sem fala detectada; revisar', 'pause': True, 'audioFadeMs': 0})
    return cuts


def find_retakes(words, size=3, window=25, seconds=15):
    """Frase recomeçada: as mesmas palavras voltam logo depois. Não trata "um" ou "é" como erro."""
    tokens, found, i = [c.bare(w['text']) for w in words], [], 0
    while i < len(tokens) - size:
        match = next((j for j in range(i + size, min(i + window, len(tokens) - size) + 1)
                      if tokens[j:j + size] == tokens[i:i + size] and words[j]['start'] - words[i]['start'] <= seconds), None)
        if match is None:
            i += 1
            continue
        found.append({'sourceIn': words[i]['start'], 'sourceOut': words[match]['start'],
                      'firstAttempt': ' '.join(w['text'] for w in words[i:match]),
                      'continuation': ' '.join(w['text'] for w in words[match:match + 8])})
        i = match
    return found


def visual_samples(runner, source, target):
    """Uma amostra por segundo, em cinza."""
    import numpy as np
    w, h = SAMPLE
    c.run(runner, [*c.FFMPEG[:-6], '-threads', '1', '-skip_frame', 'nokey', '-i', source, '-an', '-vf',
                   f'fps=1,scale={w}:{h}:flags=area,format=gray', '-f', 'rawvideo', target], 'amostras visuais')
    return np.fromfile(target, np.uint8).reshape(-1, h, w).astype(np.int16)


def visual_events(frames):
    """Mudanças grandes entre amostras (troca de assunto) e trechos parados (bons para mostrar capas)."""
    import numpy as np
    if len(frames) < 2:
        return [], []
    change = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))
    limit = max(18.0, float(np.median(change) + 4 * np.std(change)))
    scenes = [i + 1 for i, v in enumerate(change) if v >= limit]
    still, start = [], None
    for i, value in enumerate([*change, 255]):
        if value < 2.5:
            start = i if start is None else start
        elif start is not None:
            if i - start >= 3:
                still.append((start, i))
            start = None
    return scenes, still


def slow_stretches(still, silences, gap=2):
    """Junta trechos parados separados por um gesto curto e informa quanto deles é silêncio."""
    merged = []
    for start, end in still:
        if merged and start - merged[-1][1] <= gap:
            merged[-1][1] = end
        else:
            merged.append([start, end])
    return [{'start': a, 'end': b, 'silence': round(sum(max(0, min(b, y) - max(a, x)) for x, y in silences), 1)}
            for a, b in merged if b - a >= SLOW_SECONDS]


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project')
    parser.add_argument('--transcript', default='transcript.raw.json')
    args = parser.parse_args()
    video = long.Long(args.project)
    c.require(video.source.is_file(), f'Gravação não encontrada: {video.source}')
    folder, duration = video.root / 'qa', video.manifest['sourceDuration']
    wav = video.root / 'source' / 'audio-16k-mono.wav'
    wav.parent.mkdir(exist_ok=True)
    c.extract_wav(video.runner, video.source, wav)
    silences = find_silences(video.runner, wav, duration)
    raw = folder / 'visual-samples.gray'
    frames = visual_samples(video.runner, video.source, raw)
    scenes, still = visual_events(frames)
    raw.unlink()
    slow = slow_stretches(still, silences)
    transcript = video.root / args.transcript
    retakes = find_retakes(c.tokenize(c.read_json(transcript))) if transcript.exists() else None
    cuts = pause_cuts(silences, duration)
    loudness = c.measure_loudness(video.runner, video.source)
    c.write_json(folder / 'proposed-cuts.json', {'status': 'proposto; copiar para edit.json somente após revisão', 'cuts': cuts})
    c.write_json(folder / 'analysis.json', {'source': str(video.source), 'loudness': loudness, 'silences': silences,
                                            'sceneChangesSeconds': scenes, 'stillRanges': still, 'slowStretches': slow, 'retakes': retakes,
                                            'resources': c.resources(video.runner)})
    clock = lambda s: c.stamp(s * 1000, '.')  # noqa: E731
    lines = [f'# Análise — {args.project}', '', f'Volume: {loudness["integratedLufs"]} LUFS, pico {loudness["truePeakDbtp"]} dBTP.',
             '', f'## Pausas propostas para corte ({len(cuts)})', '',
             *[f'- {clock(x["sourceIn"])}–{clock(x["sourceOut"])}: {x["reason"]}' for x in cuts],
             '', '## Possíveis retomadas de fala', '',
             *(['Sem transcrição: rode `long.py <projeto> transcribe` e repita a análise.'] if retakes is None else
               [f'- {clock(x["sourceIn"])}–{clock(x["sourceOut"])}: sai “{x["firstAttempt"]}”; continua “{x["continuation"]}”' for x in retakes]
               or ['Nenhuma encontrada. O ASR pode juntar repetições; conferir também de ouvido.']),
             '', '## Mudanças visuais', '', ', '.join(clock(s) for s in scenes) or 'Nenhuma.',
             '', f'## Imagem quase parada por {SLOW_SECONDS} s ou mais (avaliar apoio visual)', '',
             *([f'- {clock(x["start"])}–{clock(x["end"])}: {x["end"] - x["start"]} s, {x["silence"]} s sem fala' for x in slow]
               or ['Nenhum.']),
             '', '## Trechos parados (possíveis capas em destaque)', '',
             *[f'- {clock(a)}–{clock(b)}' for a, b in still], '',
             'Sinais automáticos. Nenhum corte foi aplicado; conferir fala e imagem antes de aprovar.', '']
    (folder / 'analysis.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f'{len(cuts)} pausa(s), {"retomadas não analisadas (sem transcrição)" if retakes is None else f"{len(retakes)} retomada(s)"}, {len(scenes)} mudança(s) visual(is). Ver {folder / "analysis.md"}')


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError, MemoryError, RuntimeError) as error:
        sys.exit(f'ERRO: {error}')
