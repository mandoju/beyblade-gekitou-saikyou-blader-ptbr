#!/usr/bin/env python3
"""Teste automático: entra na tela Shooter e diz se ficou branca.
Uso: python3 teste_shooter.py CORE.dylib SAVE.sav ROM1.gba [ROM2.gba ...]
"""
import os
import sys
import shutil
import tempfile
import importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('emu', os.path.join(AQUI, 'emu.py'))
emu = importlib.util.module_from_spec(_s)
_s.loader.exec_module(emu)

SEQ = [('START', 90), ('A', 120), ('A', 150), ('RIGHT', 40), ('RIGHT', 40), ('A', 300)]


def testar(core, sav, rom, png=None):
    tmp = tempfile.mkdtemp()
    r = os.path.join(tmp, 'rom.gba')
    shutil.copy(rom, r)
    e = emu.Emu(core, r, tmp)
    e.carregar_sram(open(sav, 'rb').read())
    e.rodar(300)
    for b, d in SEQ:
        e.apertar(b, 6, d)
    frac = e.fracao_branca()
    if png:
        e.salvar_png(png)
    e.fechar()
    shutil.rmtree(tmp)
    return frac > 0.9, frac


if __name__ == '__main__':
    core, sav = sys.argv[1], sys.argv[2]
    for rom in sys.argv[3:]:
        branca, f = testar(core, sav, rom)
        print('%-40s %s (%.2f)' % (os.path.basename(rom), 'BRANCA' if branca else 'ok', f))
