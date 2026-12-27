"""Recorte quase quadrado para Shorts gravados de cima: acompanha livros e mãos, não rostos.

O recorte tem altura total e largura 897 em 1920x1080; só a posição horizontal muda.
"""
import common as c

SOURCE_W, SOURCE_H = 1920, 1080
CROP_W = 897  # 1080 x 1300 no Short
MAX_X = SOURCE_W - CROP_W
SAMPLE_FPS = 2
SAMPLE = (192, 108)
DEADBAND = 60
MOVE_SECONDS = .8


def validate(keyframes, label):
    c.require(isinstance(keyframes, list) and keyframes, f'{label}: crop.keyframes precisa de ao menos um ponto.')
    previous = -1
    for point in keyframes:
        c.require(c.is_time(point.get('t')) and c.is_time(point.get('x')) and point['x'] <= MAX_X,
                  f'{label}: crop.keyframes usa t em segundos do master e x entre 0 e {MAX_X}.')
        c.require(point['t'] > previous, f'{label}: crop.keyframes fora de ordem.')
        previous = point['t']


def position(keyframes, t):
    if t < keyframes[0]['t']:
        return keyframes[0]['x']
    for a, b in zip(keyframes, keyframes[1:]):
        if t < b['t']:
            return a['x'] + (b['x'] - a['x']) * (t - a['t']) / (b['t'] - a['t'])
    return keyframes[-1]['x']


def expression(keyframes, start=0):
    """Expressão do filtro crop para um trecho que começa em start, com movimento linear entre os pontos."""
    keyframes = [{'t': k['t'] - start, 'x': k['x']} for k in keyframes]
    result = f'{keyframes[-1]["x"]}'
    for a, b in reversed(list(zip(keyframes, keyframes[1:]))):
        slope = (b['x'] - a['x']) / (b['t'] - a['t'])
        result = f'if(lt(t\\,{b["t"]:.3f})\\,{a["x"]}+{slope:.4f}*(t-({a["t"]:.3f}))\\,{result})'
    if len(keyframes) > 1:
        result = f'if(lt(t\\,{keyframes[0]["t"]:.3f})\\,{keyframes[0]["x"]}\\,{result})'
    return result


def suggest(frames):
    """Escolhe a janela com mais detalhe (capas, texto) e movimento (mãos), com deslocamentos raros."""
    import numpy as np
    frames = frames.astype(np.float32)
    detail = np.abs(np.diff(frames, axis=2, prepend=frames[:, :, :1])).mean(axis=1)
    motion = np.abs(np.diff(frames, axis=0, prepend=frames[:1])).mean(axis=1)

    def normalized(columns):
        return columns / np.maximum(columns.sum(axis=1, keepdims=True), 1e-6)
    has_motion = motion.mean(axis=1, keepdims=True) > 1
    weight = normalized(detail) + np.where(has_motion, normalized(motion), 0)
    weight = weight + 1e-6  # quadro liso (tela preta): recorte central
    columns = np.arange(weight.shape[1]) + .5
    center = (weight * columns).sum(axis=1) / weight.sum(axis=1) * SOURCE_W / weight.shape[1]
    # Mediana de 2,5 s: um gesto rápido não move a câmera.
    padded = np.pad(center, 2, mode='edge')
    center = np.array([np.median(padded[i:i + 5]) for i in range(len(center))])
    target = np.clip(center - CROP_W / 2, 0, MAX_X)
    keyframes = [{'t': 0, 'x': round(float(target[0]))}]
    for i, x in enumerate(target):
        t = i / SAMPLE_FPS
        last = keyframes[-1]
        if abs(x - last['x']) > DEADBAND and t - last['t'] > MOVE_SECONDS:
            keyframes += [{'t': round(t - MOVE_SECONDS, 3), 'x': last['x']}] if t - MOVE_SECONDS > last['t'] else []
            keyframes.append({'t': round(t, 3), 'x': round(float(x))})
    return keyframes


def sample(runner, source, start, duration, target):
    import numpy as np
    w, h = SAMPLE
    c.run(runner, c.FFMPEG + ['-ss', start, '-t', duration, '-i', source, '-an', '-vf',
                              f'fps={SAMPLE_FPS},scale={w}:{h}:flags=area,format=gray', '-f', 'rawvideo', target], 'amostras do corte')
    frames = np.fromfile(target, np.uint8).reshape(-1, h, w)
    target.unlink()
    return frames
