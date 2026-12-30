"""Render a controlled material × light comparison on an existing scene."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

import plate
import surface_rules


def variant(source, slot, finish, rig):
    scene = deepcopy(source)
    if slot not in scene['materials']:
        raise ValueError(f'Unknown material slot: {slot}')
    scene['materials'][slot] = deepcopy(finish)
    for key in ('ambient', 'lights', 'environment', 'daylight'):
        scene.pop(key, None)
    scene['rig'] = {**scene.get('rig', {}), **rig}
    plate.validate(surface_rules.resolve(scene))
    return scene


def sheet(out, rows, cols, size):
    w, h = size
    margin, gap, top = 24, 8, 96
    font = ImageFont.load_default(size=16)
    label = ImageFont.load_default(size=14)
    left = margin*2 + max(int(label.getlength(s)) for s in rows)
    board = Image.new('RGB', (left + len(cols)*(w+gap) - gap + margin,
                              top + len(rows)*(h+gap) - gap + margin), '#12161b')
    draw = ImageDraw.Draw(board)
    draw.text((margin, 20), 'Surface Fidelity   /   Material Laboratory', '#f4f4ee',
              font=ImageFont.load_default(size=24))
    draw.text((margin, 64), 'FINISH', '#9ba6b2', font=label)
    for j, name in enumerate(cols):
        x = left + j*(w+gap)
        draw.text((x, 63), name, '#a7e9d2', font=font)
        for i, row in enumerate(rows):
            y = top + i*(h+gap)
            if not j:
                draw.text((margin, y+h//2), row, '#e4e7e8', font=label, anchor='lm')
            with Image.open(out/f'r{i}-c{j}'/'frame-00000.png') as cell:
                board.paste(cell, (x, y))
    board.save(out/'sheet.png')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--slot', default='sample')
    p.add_argument('--matrix', type=Path, help='JSON mapping rows to finishes, columns to rigs')
    args = p.parse_args()
    source = json.loads(args.scene.read_text())
    lib = json.loads(surface_rules.LIBRARY.read_text())
    matrix = json.loads(args.matrix.read_text()) if args.matrix else {
        'rows': {k: {'finish': k} for k in lib['finishes']},
        'columns': {k: {'name': k} for k in lib['rigs']}}
    rows, cols = matrix['rows'], matrix['columns']
    if not rows or not cols:
        p.error('Matrix needs rows and columns')
    cells = {f'r{i}-c{j}': variant(source, args.slot, finish, rig)
             for i, finish in enumerate(rows.values()) for j, rig in enumerate(cols.values())}
    render_cells(args.out, dict(matrix, slot=args.slot), cells, source['size'])


def render_cells(out, matrix, cells, size):
    out.mkdir(parents=True, exist_ok=False)
    (out/'matrix.json').write_text(json.dumps(matrix, indent=2)+'\n')
    for name, scene in cells.items():
        config = out/(name+'.json')
        config.write_text(json.dumps(scene, indent=2)+'\n')
        subprocess.run([sys.executable, '-B', str(Path(plate.__file__)), str(config),
                        str(out/name)], check=True)
    sheet(out, matrix['rows'], matrix['columns'], size)


if __name__ == '__main__':
    main()
