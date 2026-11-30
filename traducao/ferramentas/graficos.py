#!/usr/bin/env python3
"""Recursos gráficos do pacote 0 (tabela 0x08120AC8 -> 0x149EDC).

Tipos (depois de descomprimir o ECD):
  IMG\\0 modo larg alt 0  + tiles 4bpp (larg x alt tiles, ordem de linhas)
  PLT\\0 n_cores(u16) 0 0 + cores RGB555
  SCR\\0 ...              (mapa de tiles)
"""
import os
import struct
import importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('ecd', os.path.join(AQUI, 'ecd.py'))
ecd = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ecd)

PACOTE0 = 0x149EDC
QTD0 = 0x2B70 // 4


def u32(rom, a):
    return struct.unpack_from('<I', rom, a)[0]


def recurso_bruto(rom, i):
    o = u32(rom, PACOTE0 + 4 * i)
    if not o:
        return None, None
    a = PACOTE0 + o
    if rom[a:a + 3] == b'ECD':
        n_cru, tp, ts = struct.unpack_from('>III', rom, a + 4)
        return a, bytes(rom[a:a + 16 + tp])
    return a, None


def recurso(rom, i):
    a, raw = recurso_bruto(rom, i)
    return ecd.descomprimir(raw) if raw else None


def paleta(dados):
    n = struct.unpack_from('<H', dados, 4)[0]
    cores = []
    for k in range(n):
        c = struct.unpack_from('<H', dados, 8 + 2 * k)[0]
        cores.append(((c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31))
    return cores


def dims(img):
    return img[5], img[6]


def pixels(img):
    """Lista de linhas de índices de cor (0-15)."""
    w, h = dims(img)
    t = img[8:]
    W, H = w * 8, h * 8
    px = [[0] * W for _ in range(H)]
    for ty in range(h):
        for tx in range(w):
            base = (ty * w + tx) * 32
            for y in range(8):
                for x in range(8):
                    b = t[base + y * 4 + x // 2]
                    px[ty * 8 + y][tx * 8 + x] = (b >> 4) if x & 1 else (b & 15)
    return px


def para_tiles(px, w, h):
    out = bytearray()
    for ty in range(h):
        for tx in range(w):
            for y in range(8):
                for x in range(0, 8, 2):
                    a = px[ty * 8 + y][tx * 8 + x] & 15
                    b = px[ty * 8 + y][tx * 8 + x + 1] & 15
                    out.append(a | (b << 4))
    return bytes(out)
