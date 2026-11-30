#!/usr/bin/env python3
"""Jogador automático: avança pela história vencendo as batalhas.

Uso (de dentro de traducao/):
  python3 ferramentas/jogar.py ROM.gba SAVE.sav QUADROS [estado_inicial]

- Trava a rotação do jogador (0x030039C8) num valor alto, então ele não perde.
- Aperta A a cada 40 quadros (passa diálogos, escolhe comandos).
- A cada 300 quadros salva um print em screens/jogo/NNNN.png.
- Registra quais imagens (IMG) do pacote 0 aparecem na VRAM -> screens/jogo/imgs.txt
- Salva o estado final em screens/jogo/final.state (para continuar depois).
"""
import os
import sys
import struct
import shutil
import tempfile
import importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))


def mod(n):
    s = importlib.util.spec_from_file_location(n, os.path.join(AQUI, n + '.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


ex = mod('explorar')
g = mod('graficos')
ROT_JOGADOR = 0x030039C8
ORIG = mod('rom_base').caminho()


def indice_imgs():
    rom = open(ORIG, 'rb').read()
    idx = {}
    for i in range(g.QTD0):
        try:
            r = g.recurso(rom, i)
        except Exception:
            continue
        if r and r[:3] == b'IMG':
            tl = [r[8 + k:8 + k + 32] for k in range(0, len(r) - 8, 32)]
            nz = [t for t in tl if any(t) and len(set(t)) > 2]
            if len(nz) >= 3:
                idx[i] = nz
    return idx


def main():
    rom, sav, quadros = sys.argv[1], sys.argv[2], int(sys.argv[3])
    pasta = os.path.join('screens', os.environ.get('PASTA_JOGO', 'jogo'))
    os.makedirs(pasta, exist_ok=True)
    tmp = tempfile.mkdtemp()
    r = os.path.join(tmp, 'rom.gba')
    shutil.copy(rom, r)
    e = ex.emu.Emu(ex.CORE, r, tmp)
    ex.boot_menu(e, sav)
    if len(sys.argv) > 4:
        e.carregar_estado(open(sys.argv[4], 'rb').read())
    idx = indice_imgs()
    vistos = {}
    # assinatura da tela de seleção de adversário: tiles do título (recurso 1747) na ROM testada
    titulo = g.recurso(open(rom, 'rb').read(), 1747)[8:]
    assin = [titulo[k:k + 32] for k in range(0, len(titulo), 32) if len(set(titulo[k:k + 32])) > 3][:6]
    escolhendo = 0
    for q in range(quadros):
        v = struct.unpack('<H', e.ler(ROT_JOGADOR, 2))[0]
        if 0 < v < 400:
            e.escrever(ROT_JOGADOR, struct.pack('<H', 400))
        if q % 30 == 0:
            vr = e.ler(0x06000000, 0x10000)
            na_selecao = all(t in vr for t in assin)
            if na_selecao and escolhendo == 0:
                escolhendo = 1
        if escolhendo:                   # na seleção: DIREITA, espera, A
            fase = escolhendo
            e.apertados = {7} if fase in range(1, 6) else ({8} if fase in range(60, 66) else set())
            escolhendo = escolhendo + 1 if escolhendo < 90 else 0
        elif q % 40 == 0:
            e.apertados = {8}            # A
        elif q % 40 == 4:
            e.apertados = set()
        e.rodar(1)
        if q % 300 == 299:
            e.salvar_png(os.path.join(pasta, '%05d.png' % q))
            vram = e.ler(0x06000000, 0x18000)
            vt = {vram[k:k + 32] for k in range(0, len(vram), 32)}
            for i, nz in idx.items():
                if i not in vistos and sum(1 for t in nz if t in vt) >= max(3, len(nz) // 2):
                    vistos[i] = q
    with open(os.path.join(pasta, 'imgs.txt'), 'w') as f:
        for i, q in sorted(vistos.items(), key=lambda x: x[1]):
            f.write('%d %d\n' % (i, q))
    open(os.path.join(pasta, 'final.state'), 'wb').write(e.salvar_estado())
    print('%d quadros; %d imagens vistas' % (quadros, len(vistos)))
    e.fechar()


if __name__ == '__main__':
    main()
