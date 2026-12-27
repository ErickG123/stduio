"""Volume da voz: análise de cada gravação, nivelamento por trecho e volume padrão.

A voz é gravada no microfone do celular e às vezes baixa de tom no meio da fala. Um ganho único não resolve:
os trechos baixos sobem sozinhos, com rampas suaves, e as pausas não sobem junto.
"""
import math
import wave

import common as c

# Valores da amostra que Erick escolheu de ouvido em 27/12/2026. Com -14 LUFS e ajustes mais fortes, a voz
# passava 10% do tempo no pico e soava estourada; aqui passa 4%.
STANDARD = {'targetLufs': -16, 'truePeakDbtp': -1.5, 'limiter': True, 'leveling': True}
RATE, HOP = 16000, 800  # análise em quadros de 50 ms
WINDOW = 1.6  # s: menor que uma frase, maior que uma palavra; preserva a entonação
KEEP = 2.5  # dB de variação natural que ninguém mexe
STRENGTH, MAX_UP, MAX_DOWN = .6, 7, 2
PAUSE_DOWN = 3  # dB: as pausas descem um pouco, porque o ganho geral sobe o som da sala
# Compressão leve antes do limitador, para ele trabalhar menos. DRIVE baixa a voz antes dela; MAKEUP é o que ela tira.
COMPRESSOR = 'acompressor=threshold=-18dB:ratio=1.8:attack=15:release=250:knee=8:detection=rms'
DRIVE, MAKEUP = 4, 2
QUIET = 4  # dB abaixo do normal: trecho citado no relatório
NOISE_CLEAN, NOISE_BAD = -52, -42  # dB do ruído já no volume final: acima do 1º, redução leve; do 2º, aviso
LOW_SOURCE = -30  # LUFS: gravação baixa demais, mesmo para o celular
TONE = (-32, -18)  # dB entre 2–5 kHz e 250–500 Hz; as gravações de Erick ficam perto de -25
HEADROOM = 12  # dB guardados no arquivo intermediário para nada estourar antes do limitador
# A música da marca fica sempre abaixo da voz, em LU.
MUSIC_BELOW = {'intro': 2, 'endScreen': 5, 'short': 6}


def validate(audio, require):
    if 'targetLufs' in audio:
        require(-24 <= audio['targetLufs'] <= -13 and -6 <= audio.get('truePeakDbtp', -1.5) <= -1,
                'audio: use targetLufs entre -24 e -13 e truePeakDbtp entre -6 e -1.')
        require(not audio.get('gainDb'), 'audio: use targetLufs ou gainDb, não os dois.')
    for key in ('limiter', 'leveling'):
        require('targetLufs' in audio or not audio.get(key), f'audio: {key} precisa de targetLufs.')
    require(audio.get('limiter') or not audio.get('leveling'), 'audio: leveling precisa de limiter.')


def smooth(values, seconds):
    import numpy as np
    radius = max(1, round(seconds * RATE / HOP))
    kernel = np.hanning(2 * radius + 1)
    return np.convolve(np.pad(values, radius, mode='edge'), kernel / kernel.sum(), 'valid')


def runs(mask):
    import numpy as np
    edges = np.flatnonzero(np.diff(np.concatenate(([0], mask.astype(np.int8), [0]))))
    return list(zip(edges[::2].tolist(), edges[1::2].tolist()))


def analyze(path, music=()):
    """Mede um WAV mono de 16 kHz: nível da fala a cada 50 ms, trechos baixos, ruído e timbre."""
    import numpy as np
    freq = np.fft.rfftfreq(HOP, 1 / RATE)
    # Peso parecido com o do LUFS: menos grave, um pouco mais de agudo.
    weight = (freq ** 2 / (freq ** 2 + 38 ** 2)) ** 2 * (1 + 1.51 * freq ** 2 / (freq ** 2 + 1500 ** 2))
    window, spectra, levels = np.hanning(HOP), [], []
    with wave.open(str(path), 'rb') as f:
        c.require(f.getframerate() == RATE and f.getnchannels() == 1, 'Análise de voz exige WAV mono de 16 kHz.')
        while data := f.readframes(HOP * 1200):
            x = np.frombuffer(data, np.int16)[:len(data) // 2 // HOP * HOP].reshape(-1, HOP) / 32768
            power = np.abs(np.fft.rfft(x * window, axis=1)) ** 2 * 2 / (HOP * (window ** 2).sum())
            levels.append(10 * np.log10((power * weight).sum(axis=1) + 1e-12))
            spectra.append(power.astype(np.float32))
    c.require(levels and sum(map(len, levels)), 'Áudio vazio.')
    level, power = np.concatenate(levels), np.concatenate(spectra)
    for start, end in music:  # intro e encerramento não são voz
        level[int(start * RATE / HOP):math.ceil(end * RATE / HOP)] = -120
    real = level[level > -100]  # silêncio digital não conta como ruído da sala
    floor = float(np.percentile(real, 5)) if len(real) else -100.0
    loud = float(np.percentile(real, 90)) if len(real) else -100.0
    # O teto protege falas sem nenhuma pausa, em que o "ruído" medido já é voz.
    speech = level > min(max(floor + 10, loud - 26), loud - 14)
    for a, b in runs(~speech):  # respiro curto dentro da frase
        if b - a <= 5:
            speech[a:b] = True
    for a, b in runs(speech):  # clique ou batida isolada não é fala
        if b - a <= 3:
            speech[a:b] = False
    result = {'speech': speech, 'floor': floor, 'speechSeconds': float(speech.sum()) * HOP / RATE}
    if speech.sum() < 20:
        return {**result, 'level': None}
    # Nível local: energia só dos quadros com fala, numa janela que acompanha a frase.
    energy = np.where(speech, 10 ** (level / 10), 0)
    local = 10 * np.log10(smooth(energy, WINDOW / 2) / np.maximum(smooth(speech.astype(float), WINDOW / 2), 1e-3) + 1e-12)
    indices = np.flatnonzero(speech)
    local = np.interp(np.arange(len(level)), indices, local[indices])
    normal = float(np.median(local[speech]))
    pauses = level[~speech & (level > -100)]

    def band(low, high):
        return 10 * math.log10(float(power[speech][:, (freq >= low) & (freq < high)].mean()) + 1e-15)
    quiet = [{'start': round(a * HOP / RATE, 2), 'end': round(b * HOP / RATE, 2),
              'belowDb': round(normal - float(local[a:b][speech[a:b]].mean()), 1)}
             for a, b in runs(local < normal - QUIET) if speech[a:b].sum() >= 8]
    return {**result, 'level': normal, 'local': local, 'quiet': quiet,
            'spreadDb': round(float(np.percentile(local[speech], 95) - np.percentile(local[speech], 5)), 1),
            'noise': float(np.median(pauses)) if len(pauses) > 10 else None,  # sem pausas não há como medir a sala
            'toneDb': round(band(2000, 5000) - band(250, 500), 1)}


def gain_curve(info):
    """Ganho em dB por quadro: aproxima trechos baixos e altos do normal, sem subir as pausas."""
    import numpy as np
    distance = info['level'] - info['local']
    gain = np.sign(distance) * np.maximum(np.abs(distance) - KEEP, 0) * STRENGTH
    gain = np.clip(gain, -MAX_DOWN, MAX_UP)
    # A subida cobre a frase inteira, com 100 ms de folga; as pausas descem de leve.
    near = np.convolve(info['speech'], np.ones(5), 'same') > 0
    return smooth(np.where(near, gain, -PAUSE_DOWN), .15)


def apply_curve(source, target, curve):
    """Aplica a curva em blocos de 1 s, sem carregar o áudio inteiro."""
    import numpy as np
    with wave.open(str(source), 'rb') as f, wave.open(str(target), 'wb') as out:
        rate, channels = f.getframerate(), f.getnchannels()
        out.setparams((channels, 4, rate, 0, 'NONE', ''))
        centers, position = (np.arange(len(curve)) + .5) * HOP / RATE, 0
        while data := f.readframes(rate):
            x = np.frombuffer(data, np.int16).reshape(-1, channels)
            gain = np.interp((position + np.arange(len(x))) / rate, centers, curve) - HEADROOM
            out.writeframes((x * (10 ** (gain / 20) * 65536)[:, None]).clip(-2 ** 31, 2 ** 31 - 1).astype('<i4').tobytes())
            position += len(x)


def treat(runner, wav, target, audio):
    """Trata a fala já editada (WAV 48 kHz) e devolve o relatório. Só a voz passa por aqui, nunca a música."""
    mono, leveled = target.with_name('voz-analise.wav'), target.with_name('voz-nivelada.wav')
    c.extract_wav(runner, wav, mono)
    info = analyze(mono)
    c.require(info['level'] is not None, 'Não encontrei fala no áudio para ajustar o volume.')
    before = c.measure_loudness(runner, wav)
    source, headroom, compressor, pause = wav, 0, [], 0
    if audio.get('leveling'):
        apply_curve(wav, leveled, gain_curve(info))
        source, headroom, compressor, pause = leveled, HEADROOM, [COMPRESSOR], MAKEUP - PAUSE_DOWN
    goal, ceiling = audio['targetLufs'], audio.get('truePeakDbtp', -1.5) - .5
    gain = goal - c.measure_loudness(runner, source)['integratedLufs']
    noise = -99 if info['noise'] is None else info['noise'] + gain - headroom + pause
    filters, actions = [], []
    if noise > NOISE_CLEAN:
        # O afftdn atrasa o som em 1200 amostras (25 ms); sem o corte, a voz sairia de sincronia.
        filters.append(f'apad=pad_len=1200,afftdn=nr=8:nf={max(-80, min(-20, info["noise"] - headroom)):.0f}:tn=1,'
                       'atrim=start_sample=1200,asetpts=PTS-STARTPTS')
        actions.append('redução leve de ruído')
    if not TONE[0] <= info['toneDb'] <= TONE[1]:
        shelf = max(-3, min(3, (TONE[0] if info['toneDb'] < TONE[0] else TONE[1]) - info['toneDb']))
        filters.append(f'highshelf=f=2000:g={shelf:.1f}')
        actions.append(f'agudos {shelf:+.1f} dB')
    first = gain  # o compressor sempre recebe a voz no mesmo nível, seja qual for a gravação
    for _ in range(4):
        # Em 192 kHz o limitador enxerga os picos entre amostras.
        chain = [*filters, f'volume={first - DRIVE if compressor else first:.2f}dB', *compressor, f'volume={gain - first + (DRIVE if compressor else 0):.2f}dB', 'aresample=192000',
                 f'alimiter=limit={10 ** (ceiling / 20):.4f}:attack=5:release=80:level=0:latency=1', 'aresample=48000']
        c.run(runner, c.FFMPEG + ['-i', source, '-af', ','.join(chain), '-c:a', 'pcm_s16le', target], 'volume da voz')
        after = c.measure_loudness(runner, target)
        missing = goal - after['integratedLufs']
        if abs(missing) < .3:
            break
        gain += missing
    c.extract_wav(runner, target, mono)
    result = analyze(mono)
    mono.unlink()
    leveled.unlink(missing_ok=True)
    warnings = []
    if before['integratedLufs'] < LOW_SOURCE:
        warnings.append(f'gravação baixa demais ({before["integratedLufs"]:.1f} LUFS)')
    if noise > NOISE_BAD:
        warnings.append('o ruído do ambiente aparece no volume final; ouvir com atenção')
    if abs(missing) >= .5:
        warnings.append(f'o volume parou em {after["integratedLufs"]:.1f} LUFS')
    return {'before': before, 'after': after, 'gainDb': round(gain - headroom, 2),
            'spreadBeforeDb': info['spreadDb'], 'spreadAfterDb': result['spreadDb'],
            'noiseBeforeDb': info['noise'] and round(info['noise'], 1), 'noiseAfterDb': result.get('noise') and round(result['noise'], 1),
            'toneDb': info['toneDb'], 'quiet': info['quiet'] if audio.get('leveling') else [],
            'actions': actions, 'warnings': warnings}


def recheck(wav, music=()):
    """Mede de novo o arquivo exportado: a voz ainda tem trechos baixos?"""
    info = analyze(wav, music)
    if info['level'] is None:
        return None
    print(f'  voz no arquivo pronto: diferença de {info["spreadDb"]} dB entre baixo e alto; {len(info["quiet"])} trecho(s) ainda baixo(s)'
          + (', o maior em ' + clock(max(info['quiet'], key=lambda q: q['belowDb'])['start']) if info['quiet'] else ''))
    return {'spreadDb': info['spreadDb'], 'quiet': info['quiet']}


def clock(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def write_report(folder, report, name):
    """Relatório curto de cada vídeo; os tempos são os da fala editada, sem a intro."""
    folder.mkdir(parents=True, exist_ok=True)
    c.write_json(folder / 'voz.json', report)
    before, after = report['before'], report['after']
    lines = [f'# Voz: {name}', '', '| | Antes | Depois |', '|---|---|---|',
             f'| Volume | {before["integratedLufs"]:.1f} LUFS | {after["integratedLufs"]:.1f} LUFS |',
             f'| Pico | {before["truePeakDbtp"]:.1f} dBTP | {after["truePeakDbtp"]:.1f} dBTP |',
             f'| Diferença entre fala baixa e alta | {report["spreadBeforeDb"]} dB | {report["spreadAfterDb"]} dB |',
             f'| Som da sala nas pausas | {report["noiseBeforeDb"] or "sem pausa"} dB | {report["noiseAfterDb"] or "sem pausa"} dB |', '',
             f'Ganho geral: {report["gainDb"]:+.1f} dB. Outros ajustes: {", ".join(report["actions"]) or "nenhum foi necessário"}.', '',
             *[f'**Atenção:** {w}.\n' for w in report['warnings']],
             f'## Trechos em que a voz baixou ({len(report["quiet"])})', '',
             *[f'- {clock(q["start"])} a {clock(q["end"])}: {q["belowDb"]} dB abaixo do normal' for q in report['quiet']]]
    (folder / 'voz.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'  voz: {before["integratedLufs"]:.1f} para {after["integratedLufs"]:.1f} LUFS; {len(report["quiet"])} trecho(s) baixo(s); '
          f'diferença entre baixo e alto de {report["spreadBeforeDb"]} para {report["spreadAfterDb"]} dB; '
          f'ajustes: {", ".join(report["actions"]) or "só volume"}')
    for text in report['warnings']:
        print(f'  ATENÇÃO: {text}')


def music_gain(runner, piece, key, target_lufs):
    """Ganho para a música da marca ficar no lugar certo em relação à voz."""
    return round(target_lufs - MUSIC_BELOW[key] - c.measure_loudness(runner, piece)['integratedLufs'], 2)


def even_gains(infos):
    """Ganho fixo por clipe para a fala ficar no mesmo nível; clipe sem fala não muda."""
    levels = sorted(i['level'] for i in infos if i['level'] is not None and i['speechSeconds'] >= 2)
    if len(levels) < 2:
        return [0.0] * len(infos)
    middle = levels[len(levels) // 2]
    return [round(max(-12, min(12, middle - i['level'])), 1) if i['level'] is not None and i['speechSeconds'] >= 2 else 0.0
            for i in infos]
