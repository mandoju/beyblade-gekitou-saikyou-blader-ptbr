#!/usr/bin/env python3
"""Gera texto no estilo 'grosso com contorno e degradê' dos gráficos do jogo
(nomes do NEXT BATTLE!!, Jogador/Rival). Saída: matriz de índices de paleta."""
from PIL import Image, ImageDraw, ImageFont

import os
FONTES = os.environ.get('FONTES_TTF', '/System/Library/Fonts/Supplemental/').rstrip('/') + '/'


def nucleo(texto, fonte='Arial Narrow Bold Italic.ttf', tam=15, alt_max=13, espaco=0, ref=None, inteiro=False):
    """ref: texto de referência para a altura (ex.: 'ÁHgy'); assim palavras com e sem
    acento saem do mesmo tamanho. inteiro: desenha o texto de uma vez (com o kerning da fonte) em vez
    de letra por letra; no itálico, letra por letra deixa buracos (o 'B l' de 'Blader')."""
    f = ImageFont.truetype(FONTES + fonte, tam)
    im = Image.new('L', (len(texto) * tam * 2 + 8, tam * 2), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = '1'                       # sem anti-aliasing
    x = 2
    if inteiro:
        d.text((x, 0), texto, font=f, fill=255)
    for ch in ('' if inteiro else texto):
        d.text((x, 0), ch, font=f, fill=255)
        x += int(d.textlength(ch, font=f)) + espaco
    bb = im.getbbox()
    if ref:
        r = Image.new('L', im.size, 0)
        dr = ImageDraw.Draw(r)
        dr.fontmode = '1'
        dr.text((2, 0), ref, font=f, fill=255)
        rb = r.getbbox()
        bb = (bb[0], min(bb[1], rb[1]), bb[2], max(bb[3], rb[3]))
    im = im.crop(bb)
    if im.height > alt_max:
        im = im.resize((im.width, alt_max), Image.NEAREST)
    return [[1 if im.getpixel((x, y)) > 127 else 0 for x in range(im.width)] for y in range(im.height)]


def estilizar(nuc, largura, altura=16, contorno=10, degrade=(8, 8, 7, 7, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1),
              alinhar='esq', brilho=None):
    h, w = len(nuc), len(nuc[0])
    W, H = largura, altura
    px = [[0] * W for _ in range(H)]
    ox = 1 if alinhar == 'esq' else max(1, (W - w) // 2)
    oy = max(1, (H - h) // 2)
    for y in range(h):
        for x in range(w):
            if nuc[y][x] and 0 <= ox + x < W and 0 <= oy + y < H:
                px[oy + y][ox + x] = degrade[min(y, len(degrade) - 1)]
    out = [row[:] for row in px]
    for y in range(H):
        for x in range(W):
            if px[y][x] == 0 and any(0 <= y + dy < H and 0 <= x + dx < W and px[y + dy][x + dx]
                                     for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                out[y][x] = contorno
    if brilho:                              # pontinho claro no canto sup. esq. de cada traço
        for y in range(1, H):
            for x in range(1, W):
                if px[y][x] and out[y - 1][x] == contorno and out[y][x - 1] == contorno:
                    out[y][x] = brilho
    return out


def largura_texto(nuc):
    return len(nuc[0]) + 2
