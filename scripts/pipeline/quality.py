"""Conferência do arquivo entregue: formato, taxa de dados, nitidez, cor e quadros repetidos.

A nitidez é medida contra o mesmo quadro montado de novo a partir da gravação, sem compressão.
"""
import re

import common as c

# Limites folgados para o preset atual; um render abaixo deles perdeu detalhe visível ou trocou a cor.
MIN_PSNR, MIN_SHARPNESS, MAX_COLOR = 36, .85, 2
MIN_MBPS = 8
MAX_REPEATED = .005
RGB = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'


def compare(reference, delivered):
    """PSNR de luminância, detalhe fino preservado (1 = igual) e desvio médio de cor (0 a 255)."""
    import numpy as np
    from PIL import Image
    a, b = (np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) for p in (reference, delivered))
    c.require(a.shape == b.shape, f'Tamanhos diferentes: {a.shape} e {b.shape}')
    la, lb = (x @ np.array([.2126, .7152, .0722], np.float32) for x in (a, b))

    def detail(x):
        return float(np.abs(4 * x[1:-1, 1:-1] - x[:-2, 1:-1] - x[2:, 1:-1] - x[1:-1, :-2] - x[1:-1, 2:]).mean())
    error = float(((la - lb) ** 2).mean())
    return {'psnr': round(99.0 if error == 0 else min(99.0, 10 * np.log10(255 ** 2 / error).item()), 2),
            'sharpness': round(detail(lb) / detail(la), 3) if detail(la) > .05 else 1.0,
            'color': round(float(np.abs(a.mean((0, 1)) - b.mean((0, 1))).max()), 2)}


def fidelity(runner, video, samples, folder):
    """samples: (rótulo, argumentos de entrada, grafo que termina em [v], quadro no trecho, quadro no vídeo)."""
    report = []
    for i, (label, args, graph, index, position) in enumerate(samples):
        reference, delivered = folder / f'reference-{i}.png', folder / f'delivered-{i}.png'
        c.run(runner, c.FFMPEG + args + ['-filter_complex', f"{graph};[v]select='eq(n\\,{index})',{RGB}[r]", '-map', '[r]', '-an',
                                         '-frames:v', '1', '-update', '1', reference], f'referência {label}')
        # Meio quadro antes: a busca entrega o primeiro quadro a partir do tempo pedido.
        c.run(runner, c.FFMPEG + ['-ss', f'{max(0, (position - .5) / c.FPS):.6f}', '-i', video, '-vf', RGB, '-an',
                                  '-frames:v', '1', '-update', '1', delivered], f'entrega {label}')
        report.append({'sample': label, 'frame': position, **compare(reference, delivered)})
    return report


def repeated(changes, still=.02, moving=.2):
    """Quadros iguais ao anterior no meio de movimento: imagem parada de verdade não conta."""
    return [i for i in range(1, len(changes) - 1)
            if changes[i] < still and changes[i - 1] > moving and changes[i + 1] > moving]


def repeated_frames(runner, video, region):
    graph = f'crop={region},format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-'
    out, _ = runner.run([str(a) for a in c.FFMPEG + ['-i', video, '-an', '-vf', graph, '-f', 'null', '-']], 'quadros repetidos')
    changes = [float(x) for x in re.findall(r'YAVG=([\d.]+)', out.read_text(encoding='utf-8', errors='replace'))]
    return {'frames': len(changes) + 1, 'repeatedAt': [round((i + 1) / c.FPS, 2) for i in repeated(changes)]}


def warn_small_source(runner, source, needed):
    out, _ = runner.run(['ffprobe', '-v', 'error', '-threads', '1', '-select_streams', 'v:0', '-show_entries', 'stream=height',
                         '-of', 'json', str(source)], 'resolução da fonte')
    height = c.read_json(out)['streams'][0]['height']
    if height < needed:
        print(f'  conferir: a fonte tem {height} linhas e o vídeo ocupa {needed}; use a gravação original em 4K, se ela existir.')


def check(runner, video, size, samples, region, folder):
    """Grava quality.json; falha se o arquivo não tiver a qualidade esperada."""
    out, _ = runner.run(['ffprobe', '-v', 'error', '-threads', '1', '-show_entries',
                         'stream=codec_type,profile,width,height,avg_frame_rate,bit_rate,color_space,color_range,sample_rate,channels',
                         '-of', 'json', str(video)], 'formato')
    streams = {s['codec_type']: s for s in c.read_json(out)['streams']}
    picture, sound = streams['video'], streams['audio']
    mbps = round(int(picture['bit_rate']) / 1e6, 1)
    frames, repeats = fidelity(runner, video, samples, folder), repeated_frames(runner, video, region)
    problems = []
    for passed, text in (
            ((picture['width'], picture['height']) == size, f'resolução {picture["width"]}x{picture["height"]}'),
            (picture['avg_frame_rate'] == f'{c.FPS}/1', f'{picture["avg_frame_rate"]} quadros por segundo'),
            (picture['profile'] == 'High', f'perfil {picture["profile"]}'),
            ((picture.get('color_space'), picture.get('color_range')) == ('bt709', 'tv'), 'cor sem BT.709'),
            ((sound['sample_rate'], sound['channels']) == ('48000', 2), 'áudio fora de 48 kHz estéreo'),
            (len(repeats['repeatedAt']) <= MAX_REPEATED * repeats['frames'] + 1, f'quadros repetidos em {repeats["repeatedAt"][:10]}')):
        if not passed:
            problems.append(text)
    problems += [f'{x["sample"]}: PSNR {x["psnr"]}, nitidez {x["sharpness"]}, cor {x["color"]}' for x in frames
                 if x['psnr'] < MIN_PSNR or not MIN_SHARPNESS <= x['sharpness'] <= 1.15 or x['color'] > MAX_COLOR]
    c.write_json(folder / 'quality.json', {'video': str(video), 'megabitsPerSecond': mbps, 'format': streams, 'fidelity': frames,
                                           **repeats, 'problems': problems, 'passed': not problems})
    if mbps < MIN_MBPS:
        print(f'  conferir: {mbps} Mb/s é pouco para gravação real em 1080p.')
    c.require(not problems, f'Qualidade abaixo do padrão em {video}: {"; ".join(problems)}')
    print(f'  qualidade: {size[0]}x{size[1]}, {mbps} Mb/s, PSNR mínimo {min(x["psnr"] for x in frames)}, '
          f'nitidez mínima {min(x["sharpness"] for x in frames)}, {len(repeats["repeatedAt"])} quadro(s) repetido(s)')
