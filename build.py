#!/usr/bin/env python3
"""Monta a ROM traduzida e o patch BPS a partir da SUA ROM japonesa.

Uso:
  python3 build.py                # procura a ROM em rom/beyblade_jp.gba
  python3 build.py caminho/da/rom.gba
  BEYBLADE_ROM=... python3 build.py

Gera:
  build/beyblade_ptbr.gba   ROM traduzida
  build/beyblade_ptbr.bps   patch BPS (o que se distribui)

Precisa de Python 3 com pillow. Os títulos em gráfico usam fontes do macOS
(Arial Narrow Bold Italic e Impact); em outro sistema, aponte FONTES_TTF para
uma pasta com esses arquivos .ttf.
"""
import hashlib
import importlib.util
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
FERR = os.path.join(RAIZ, 'traducao', 'ferramentas')
TRAD = os.path.join(RAIZ, 'traducao')


def mod(nome):
    sp = importlib.util.spec_from_file_location(nome, os.path.join(FERR, nome + '.py'))
    m = importlib.util.module_from_spec(sp)
    sys.modules[nome] = m
    sp.loader.exec_module(m)
    return m


def main():
    rom_base = mod('rom_base')
    caminho = sys.argv[1] if len(sys.argv) > 1 else rom_base.caminho()
    original = open(caminho, 'rb').read()
    rom_base.conferir(original)
    print('ROM base OK:', caminho)

    # juntar os lotes (fonte da verdade) nos TSVs principais
    for s in ('juntar_lotes.py', 'juntar_sistema.py'):
        subprocess.run([sys.executable, '-I', os.path.join(FERR, s)], cwd=TRAD, check=True)

    sys.path.insert(0, FERR)
    texto = mod('texto')
    rom = bytearray(original)
    texto.montar(rom, os.path.join(TRAD, 'script.tsv'), os.path.join(TRAD, 'sistema.tsv'))

    os.makedirs(os.path.join(RAIZ, 'build'), exist_ok=True)
    saida = os.path.join(RAIZ, 'build', 'beyblade_ptbr.gba')
    open(saida, 'wb').write(rom)

    bps = mod('bps')
    patch = bps.criar(original, bytes(rom))
    if bps.aplicar(original, patch) != bytes(rom):
        raise SystemExit('ERRO: o patch não reproduz a ROM')
    arq_patch = os.path.join(RAIZ, 'build', 'beyblade_ptbr.bps')
    open(arq_patch, 'wb').write(patch)

    print()
    print('ROM:   %s  (SHA-1 %s)' % (saida, hashlib.sha1(rom).hexdigest()))
    print('Patch: %s  (%d KB, conferido)' % (arq_patch, len(patch) // 1024))


if __name__ == '__main__':
    main()
