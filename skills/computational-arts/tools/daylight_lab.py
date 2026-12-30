"""Compare finishes under a rotation-only sweep of one physical sky."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

import material_lab
import plate
import surface_rules as rules


def study(scene, slot, finishes, rotations):
    if 'daylight' not in scene or slot not in scene['materials'] or slot == scene['floor']:
        raise ValueError('Use a daylight scene and a separate subject material slot')
    plate.validate(rules.resolve(scene))
    rows = {name: {'finish': name} for name in finishes}
    cols = {f'{r} deg': {'rotation': r} for r in rotations}
    if not rows or len(rows) != len(finishes) or not cols or len(set(r % 360 for r in rotations)) != len(rotations):
        raise ValueError('Choose distinct finishes and distinct sun directions')
    cells = {}
    for i, row in enumerate(rows.values()):
        for j, col in enumerate(cols.values()):
            cell = deepcopy(scene)
            cell['materials'][slot] = row.copy()
            cell['daylight'].update(col)
            plate.validate(rules.resolve(cell))
            cells[f'r{i}-c{j}'] = cell
    return dict(rows=rows, columns=cols, slot=slot), cells


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--slot', default='sample')
    p.add_argument('--finishes', nargs='+', default=['cast_concrete', 'rain_concrete'])
    p.add_argument('--rotations', nargs='+', type=float, default=[35, 100, 260])
    args = p.parse_args()
    scene = json.loads(args.scene.read_text())
    matrix, cells = study(scene, args.slot, args.finishes, args.rotations)
    material_lab.render_cells(args.out, matrix, cells, scene['size'])
