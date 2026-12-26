"""Valida shorts.json, edit.json e os manifestos antigos de todos os projetos (npm run manifest:check)."""
import sys

import common as c
import long
import shorts

LEGACY_KEYS = ('keptSegments', 'segmentsKept', 'removedRanges', 'cuts')


def legacy_ranges(manifest):
    """Lê as variações usadas até a edição de Hirayasumi e devolve (lista, início, fim)."""
    for key in LEGACY_KEYS:
        for item in manifest.get(key) or []:
            if isinstance(item, list):
                start, end = item[:2]
            else:
                start = next((item[k] for k in ('sourceIn', 'sourceInSeconds', 'in', 'start', 'startSeconds') if k in item), None)
                end = next((item[k] for k in ('sourceOut', 'sourceOutSeconds', 'out', 'end', 'endSeconds') if k in item), None)
            yield key, start, end


def check_legacy(manifest):
    count = 0
    for key, start, end in legacy_ranges(manifest):
        c.require(c.is_time(start) and c.is_time(end) and end > start, f'{key}: intervalo inválido {start}–{end}')
        count += 1
    c.require(count, 'nenhum corte reconhecido')
    return f'{count} intervalos (formato antigo)'


def main():
    c.utf8_output()
    failures = 0
    checks = [('shorts.json', lambda m: f'{len(shorts.validate(m)["clips"])} corte(s)'),
              ('edit.json', lambda m: f'{long.Timeline(long.validate(m)).duration:.2f} s de saída'),
              ('edit-manifest*.json', check_legacy)]
    for project in sorted(p for p in c.PROJECTS.iterdir() if p.is_dir()):
        for pattern, check in checks:
            for path in sorted(project.glob(pattern)):
                label = f'{project.name}/{path.name}'
                try:
                    print(f'OK {label}: {check(c.read_json(path))}')
                except (ValueError, KeyError, TypeError) as error:
                    failures += 1
                    print(f'ERRO {label}: {error}', file=sys.stderr)
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
