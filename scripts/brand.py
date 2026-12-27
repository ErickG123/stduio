"""Renderiza a intro, a tela final e o encerramento dos Shorts, um de cada vez, em <mediaRoot>/_marca.

Uso: npm run brand            as três peças
     npm run brand -- intro   somente uma (intro, endscreen ou short)
A intro usa as imagens listadas em <mediaRoot>/_marca/capas/fontes.json e a música de public/audio/private/
(origem e licença em intro-musica.md, na mesma pasta).
"""
import argparse
import os
import shutil
import sys

HERE = __import__('pathlib').Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'pipeline')]
import brand_spines  # noqa: E402
import common as c  # noqa: E402

PIECES = {'intro': ('ChannelIntro16x9', 'intro.mp4', 'intro-tema.wav'),
          'endscreen': ('ChannelEndScreen16x9', 'tela-final.mp4', 'final-tema.wav'),
          'short': ('ShortClosing9x16', 'encerramento-short.mp4', 'short-tema.wav')}
MUSIC = c.WORKSPACE / 'public/audio/private/maou_bgm_neorock54.mp3'
# Trechos da música: a intro começa numa batida forte; a tela final fica mais baixa, sob os elementos.
# (início, duração, LUFS, saída, entrada). No Short, a batida cai na entrada da logo, já com o volume cheio.
CUTS = {'intro-tema.wav': (5.949, 5, -15, .5, .03), 'final-tema.wav': (32.0, 15, -23, 1.5, .03),
        'short-tema.wav': (5.649, 4.5, -24, 1.2, .3)}
CLI = c.WORKSPACE / 'node_modules/@remotion/cli/remotion-cli.js'


def main():
    c.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('piece', nargs='?', choices=list(PIECES))
    args = parser.parse_args()
    folder = c.media_root() / '_marca'
    folder.mkdir(parents=True, exist_ok=True)
    runner = c.make_runner(folder / 'logs')
    # O empacotador do Remotion passa um pouco de 1 GiB sem cache; a parada com menos de 25% de RAM livre continua valendo.
    runner.maximum = 1536
    os.chdir(c.WORKSPACE)
    # O Remotion copia a pasta public inteira a cada render. Só a logo e os áudios da marca são necessários;
    # copiar as filmagens junto gasta memória e disco.
    public = folder / 'public'
    for part in ('brand', 'audio/brand', 'covers'):
        (public / part).mkdir(parents=True, exist_ok=True)
    shutil.copytree(c.WORKSPACE / 'public/brand', public / 'brand', dirs_exist_ok=True)
    c.require(MUSIC.is_file(), f'Música não encontrada: {MUSIC}')
    for name, (start, seconds, lufs, fade, rise) in CUTS.items():
        filters = (f'loudnorm=I={lufs}:TP=-1.5:LRA=11,afade=t=in:d={rise},'
                   f'afade=t=out:st={seconds - fade}:d={fade},aresample=48000')
        c.run(runner, c.FFMPEG + ['-ss', start, '-t', seconds, '-i', MUSIC, '-af', filters, '-c:a', 'pcm_s16le',
                                  public / 'audio/brand' / name], f'trecho {name}')
    record = folder / 'capas/fontes.json'
    covers = [item['file'] for item in c.read_json(record)] if record.is_file() else []
    for file in covers:
        shutil.copy2(record.parent / file, public / 'covers' / file)
    if covers:
        brand_spines.build(record.parent, public / 'covers/lombadas')
    c.write_json(folder / 'intro.props.json', {'covers': covers})
    extra = {name: [f'--props={folder / "intro.props.json"}'] for name in PIECES}
    names = [args.piece] if args.piece else list(PIECES)
    # Empacotar uma vez, num processo separado, evita somar a memória do empacotador à do navegador.
    bundle = folder / 'bundle'
    shutil.rmtree(bundle, ignore_errors=True)
    c.run(runner, ['node', CLI, 'bundle', 'src/index.ts', f'--out-dir={bundle}', f'--public-dir={public}'], 'empacotar')
    for name in names:
        composition, filename, sound = PIECES[name]
        # Quadros primeiro, codificação depois: o navegador e o codificador nunca ocupam memória juntos.
        frames = folder / 'frames' / name
        shutil.rmtree(frames, ignore_errors=True)
        c.run(runner, ['node', CLI, 'render', bundle, composition, frames, '--sequence', '--concurrency', '1',
                       '--image-format', 'png', '--image-sequence-pattern', 'q-[frame].[ext]',
                       *extra.get(name, [])], f'quadros {name}')
        listing = frames / 'quadros.txt'
        images = sorted(frames.glob('q-*.png'))
        c.require(images, f'Nenhum quadro gerado em {frames}')
        c.write_concat(listing, images)
        partial = folder / f'{filename[:-4]}.partial.mp4'
        graph = f'setpts=N/{c.FPS}/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{c.COLOR}'
        c.run(runner, c.FFMPEG + ['-f', 'concat', '-safe', '0', '-i', listing, '-i', public / 'audio/brand' / sound,
                                  '-vf', graph, *c.H264_MASTER, '-c:a', 'aac', '-b:a', '320k', '-frames:v', len(images),
                                  '-movflags', '+faststart', partial], f'codificar {name}')
        os.replace(partial, folder / filename)
        shutil.rmtree(frames)
        print(f'ENTREGUE {folder / filename}')
    c.write_json(folder / 'resources.json', c.resources(runner))


if __name__ == '__main__':
    try:
        main()
    except (c.ManifestError, OSError, MemoryError, RuntimeError) as error:
        sys.exit(f'ERRO: {error}')
