#!/usr/bin/env python3
"""Renderiza uma prévia da caixa de diálogo com a fonte da ROM patcheada.
Uso: python3 previa.py ROM.gba saida.png "linha 1" "linha 2" ..."""
import sys, os, importlib.util
from PIL import Image, ImageDraw
spec = importlib.util.spec_from_file_location('pf', os.path.join(os.path.dirname(__file__), 'patch_fonte.py'))
pf = importlib.util.module_from_spec(spec); spec.loader.exec_module(pf)

def render(rom, lines, cols=24, Z=4):
    W = cols * 8 + 16; H = len(lines) * 16 + 12
    img = Image.new('RGB', (W * Z, H * Z), (60, 90, 160)); dr = ImageDraw.Draw(img)
    dr.rectangle([3 * Z, 3 * Z, (W - 3) * Z - 1, (H - 3) * Z - 1], fill=(248, 248, 232))
    for li, line in enumerate(lines):
        for ci, ch in enumerate(line):
            g = pf.get_glyph(rom, pf.char_code(ch))
            for y in range(12):
                for x in range(8):
                    if g[y] & (0x80 >> x):
                        px = 8 + ci * 8 + x; py = 6 + li * 16 + y
                        dr.rectangle([px * Z, py * Z, (px + 1) * Z - 1, (py + 1) * Z - 1], fill=(40, 40, 40))
    return img

if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read()
    render(rom, sys.argv[3:]).save(sys.argv[2])
