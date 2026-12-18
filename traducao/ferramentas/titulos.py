#!/usr/bin/env python3
"""Títulos em gráfico que usam o estilo da fonte de meia largura (1 cor, 8x12).

Cada edição: recurso IMG, retângulo de células (tile x0, tile y0, nº de tiles) e o
texto novo. O texto é desenhado com os glifos da fonte patcheada do próprio jogo,
na mesma altura em que o japonês estava, com a mesma cor (índice da paleta).

aplicar(rom, original, montador) é chamado pelo texto.py montar.
"""
import struct
import os
import importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))


def _mod(nome):
    s = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, nome + '.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


g = _mod('graficos')
ecd = g.ecd

# recurso -> lista de (tile_x, tile_y_da_faixa, n_tiles, texto_jp_original, texto_pt)
# A faixa tem 2 tiles de altura (16 px); o glifo é alinhado pela posição do original.
EDICOES = {
    1747: [
        (0, 2, 5, 'プレイヤー', '  Jog'),
        (5, 2, 4, 'たいせん', 'Desa'),
        (9, 2, 4, 'セレクト', 'ador'),
        (12, 0, 2, 'しゃ', 'fi'),
    ],
}


fg = _mod('fonte_grossa')

AMARELO = dict(contorno=10, degrade=(8, 8, 7, 7, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1), brilho=11)
AZUL = dict(contorno=5, degrade=(1, 1, 2, 2, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4), brilho=11)
LARANJA = dict(contorno=10, degrade=(6, 6, 7, 7, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9), brilho=12)

# Estilo grosso (contorno + degradê): recurso -> [(tile_x, n_tiles, texto, estilo)]
NOMES = {1792: 'Daichi', 1796: 'Tyson', 1800: 'Kai', 1804: 'Ray', 1808: 'Max', 1812: 'Nobuo',
         1816: 'Akira', 1820: 'Seiichi', 1824: 'Michael', 1828: 'Robert', 1832: 'Tala',
         1836: 'Lee', 1840: 'Mariah', 1844: 'Kevin', 1848: 'Capanga', 1852: 'Kaoru',
         1856: 'Masamune'}
GROSSO = {k: [(0, 8, v, AMARELO)] for k, v in NOMES.items()}
SUBTITULO = dict(contorno=8, degrade=(1, 1, 1, 2, 1, 1, 3, 1, 1, 2, 1, 1, 4, 1, 1), brilho=None,
                 inteiro=True, alinhar='centro')
GROSSO[2741] = [(0, 16, 'O Blader Mais Forte!', SUBTITULO)]
GROSSO[1860] = [(0, 8, 'Player I', AZUL), (8, 8, 'Player II', LARANJA), (16, 6, 'Enemy', LARANJA)]


MENU = dict(contorno=1, degrade=(10, 11, 11, 9, 12, 10, 13, 13, 11, 12, 11), brilho=14)

# Atlas de palavras do menu (sprites): recurso -> [(retângulos, texto, estilo)]
# retângulo = (tile_x, tile_y, n_tiles) com 2 tiles de altura; vários retângulos
# recebem fatias consecutivas de 8*n px do texto desenhado.
ATLAS = {
    1868: [
        ([(0, 0, 8)], 'Status', MENU),
        ([(8, 0, 8)], 'Bey Battle', MENU),
        ([(25, 0, 6)], 'Conexão', MENU),
        ([(10, 2, 5)], 'Guia', MENU),           # t15-18 são reusados pelo botão de Conexão
        ([(15, 2, 4)], '', MENU),               # ...por isso ficam vazios
        ([(19, 2, 8)], 'Custom', MENU),
        ([(27, 2, 4), (0, 4, 4)], 'Shooter', MENU),
        ([(16, 0, 9)], 'Character', MENU),
        ([(0, 2, 10)], 'Beyblade', MENU),
        ([(4, 4, 7)], 'VS Battle', MENU),
        # botão パーツこうかん (Conexão): sprites em x24 (16,4)x4, x56 (20,4)x1,
        # x52 (12,4)x4 por baixo, x84 (15,2)x4 = tiles do "Guia" (deixados vazios).
        # 4º valor = de onde a fatia sai no desenho (px); largura total 60 px.
        ([(16, 4, 4, 0), (20, 4, 1, 32), (12, 4, 4, 28)], 'Trocas', MENU, 60),
        ([(21, 4, 8)], 'Stage', MENU),
        ([(6, 6, 9)], 'Trocar', MENU),
        ([(15, 6, 5)], 'Sair', MENU),
        ([(20, 6, 12)], 'O Outro BBA', MENU),
        ([(0, 8, 20)], 'O Garoto da Montanha', MENU),
        ([(0, 10, 14)], 'World Tournament', MENU),
        ([(14, 10, 17)], 'Ásia em Chamas', MENU),
        ([(0, 12, 5)], 'Vamos!', MENU),
        ([(20, 8, 2)], 'I', MENU),                # 前 (parte 1)
        ([(22, 8, 2)], 'II', MENU),               # 後 (parte 2)
        ([(24, 8, 2)], '', MENU),                 # 編 (some)
    ],
    # tela de título e avisos de save
    2751: [
        ([(8, 0, 20)], 'Os dados salvos', MENU),
        ([(0, 2, 15)], 'serão apagados.', MENU),
        ([(16, 2, 13)], 'Tem certeza?', MENU),
        ([(0, 4, 12)], 'Dados com erro', MENU),
        ([(13, 4, 17)], 'Vou zerar os dados', MENU),
        ([(0, 6, 6)], 'Sim', MENU),
        ([(7, 6, 6)], 'Não', MENU),
        ([(22, 6, 8)], 'Novo jogo', MENU),
        ([(0, 8, 8)], 'Continuar', MENU),
        ([(9, 8, 6)], 'Start', MENU),
    ],
}


def texto_grosso(texto, largura_px, alt_max=13, ref=None, inteiro=False):
    """Maior tamanho de fonte que cabe SEM redimensionar (pixels nítidos)."""
    for fonte in ('Arial Narrow Bold Italic.ttf', 'Impact.ttf'):
        for tam in range(18, 8, -1):
            n = fg.nucleo(texto, fonte, tam, 99, ref=ref, inteiro=inteiro)
            if len(n) <= alt_max and len(n[0]) + 2 <= largura_px:
                return n
    raise ValueError('não cabe: %r' % texto)


def redesenhar_grosso(img, edicoes):
    w, h = g.dims(img)
    px = g.pixels(img)
    for tx, n, texto, est in edicoes:
        x0, W = tx * 8, n * 8
        est = dict(est)
        inteiro = est.pop('inteiro', False)
        nova = fg.estilizar(texto_grosso(texto, W, inteiro=inteiro), W, 16, **est)
        for y in range(16):
            for x in range(W):
                px[y][x0 + x] = nova[y][x]
    return img[:8] + g.para_tiles(px, w, h)


def redesenhar_atlas(img, edicoes):
    w, h = g.dims(img)
    px = g.pixels(img)
    for ed in edicoes:
        rets, texto, est = ed[:3]
        W = ed[3] if len(ed) > 3 else sum(r[2] for r in rets) * 8
        if texto:
            nova = fg.estilizar(texto_grosso(texto, W, 14, ref='ÁHgy'), W, 16, alinhar='centro', **est)
        else:
            nova = [[0] * W for _ in range(16)]
        off = 0
        for r in rets:
            tx, ty, n = r[:3]
            o = r[3] if len(r) > 3 else off
            for y in range(16):
                for x in range(n * 8):
                    px[ty * 8 + y][tx * 8 + x] = nova[y][o + x] if o + x < W else 0
            off = o + n * 8
    return img[:8] + g.para_tiles(px, w, h)


def _altura_do_glifo(px, x0, y0, rom_fonte, pf, jp):
    """Acha o deslocamento vertical que casa o glifo japonês com a imagem."""
    melhor, best = 0, -1
    for dy in range(0, 6):
        acertos = 0
        for k, ch in enumerate(jp):
            gl = pf.get_glyph(rom_fonte, pf.char_code(ch))
            for y in range(12):
                for x in range(8):
                    on = bool(gl[y] & (0x80 >> x))
                    yy = y0 + dy + y
                    if yy < len(px) and on and px[yy][x0 + k * 8 + x]:
                        acertos += 1
        if acertos > best:
            melhor, best = dy, acertos
    return melhor, best


def redesenhar(rom_fonte, pf, img, edicoes):
    w, h = g.dims(img)
    px = g.pixels(img)
    for tx, ty, n, jp, pt in edicoes:
        x0, y0 = tx * 8, ty * 8
        cor = None
        for y in range(y0, y0 + 16):
            for x in range(x0, x0 + n * 8):
                if px[y][x]:
                    cor = cor or px[y][x]
        dy, _ = _altura_do_glifo(px, x0, y0, rom_fonte, pf, jp)
        for y in range(y0, y0 + 16):           # apaga o japonês
            for x in range(x0, x0 + n * 8):
                if px[y][x] == cor:
                    px[y][x] = 0
        for k, ch in enumerate(pt[:n]):         # escreve o português
            if ch == ' ':
                continue
            gl = pf.get_glyph(rom_fonte, pf.char_code(ch))
            for y in range(12):
                for x in range(8):
                    if gl[y] & (0x80 >> x) and y0 + dy + y < y0 + 16:
                        px[y0 + dy + y][x0 + k * 8 + x] = cor
    return img[:8] + g.para_tiles(px, w, h)


def aplicar(rom, original, montador, pf):
    """rom já tem a fonte patcheada (pf.aplicar_tudo)."""
    todos = [(i, lambda img, e=e: redesenhar(rom, pf, img, e)) for i, e in EDICOES.items()]
    todos += [(i, lambda img, e=e: redesenhar_grosso(img, e)) for i, e in GROSSO.items()]
    todos += [(i, lambda img, e=e: redesenhar_atlas(img, e)) for i, e in ATLAS.items()]
    for idx, fazer in todos:
        img = g.recurso(original, idx)
        novo = fazer(img)
        a, raw = g.recurso_bruto(original, idx)
        n_cru = struct.unpack_from('>I', raw, 4)[0]
        comp = ecd.comprimir(novo, n_cru)
        assert ecd.descomprimir(comp) == novo
        end = montador.gravar_bruto(comp)
        struct.pack_into('<I', rom, g.PACOTE0 + 4 * idx, end - g.PACOTE0)
    print('títulos: %d gráficos redesenhados' % len(todos))


# ---- gráficos minúsculos (fonte 3x5) e títulos em caixa ---------------------
fm = _mod('fonte_mini')

PLACAR = {331: 'DAICHI', 332: 'TYSON', 333: 'KAI', 334: 'RAY', 335: 'MAX', 336: 'NOBUO',
          337: 'AKIRA', 338: 'SEIICHI', 339: 'MICHAEL', 340: 'ROBERT', 341: 'TALA',
          342: 'LEE', 343: 'MARIAH', 344: 'KEVIN', 345: 'KAORU'}
# etiqueta: (linha_ini, linha_fim, col_ini, col_fim, fundo, cor, texto)
ETIQUETAS = {1092: [(3, 10, 1, 29, 14, 9, 'ENEMY'), (19, 27, 1, 29, 7, 2, 'PLAYER')],
             1098: [(3, 10, 1, 29, 14, 9, 'PLAYER2'), (19, 27, 1, 29, 7, 2, 'PLAYER1')]}


def redesenhar_placar(img, texto):
    w, h = g.dims(img)
    px = g.pixels(img)
    fundo = px[7][0] or 5
    cor = 1
    larg_usada = max(x for y in range(8) for x in range(w * 8) if px[y][x]) + 1
    if fm.largura(texto) + 1 > larg_usada:
        larg_usada = w * 8
    for y in range(8):
        for x in range(larg_usada):
            px[y][x] = fundo
    lw = fm.largura(texto)
    x0 = max(0, (larg_usada - lw) // 2)
    fm.desenhar(px, texto, x0, 1, cor)
    return img[:8] + g.para_tiles(px, w, h)


def redesenhar_etiqueta(img, partes):
    w, h = g.dims(img)
    px = g.pixels(img)
    for y0, y1, x0, x1, fundo, cor, texto in partes:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[y][x] = fundo
        lw = fm.largura(texto)
        fm.desenhar(px, texto, x0 + max(0, (x1 - x0 + 1 - lw) // 2), y0 + (y1 - y0 + 1 - 5) // 2, cor)
    return img[:8] + g.para_tiles(px, w, h)


# título em caixa: recurso -> (x0, x1, y0 do glifo, cor do texto, cor do fundo, texto)
CAIXAS = {2725: (9, 112, 4, 15, 14, 'Personagem')}


def redesenhar_caixa(rom_fonte, pf, img, esp):
    x0, x1, gy, cor, fundo, texto = esp
    w, h = g.dims(img)
    px = g.pixels(img)
    for y in range(gy, min(gy + 12, h * 8)):
        for x in range(x0, x1):
            if px[y][x] == cor:
                px[y][x] = fundo
    larg = len(texto) * 8
    xs = x0 + max(0, (x1 - x0 - larg) // 2)
    for k, ch in enumerate(texto):
        if ch == ' ':
            continue
        gl = pf.get_glyph(rom_fonte, pf.char_code(ch))
        for y in range(12):
            for x in range(8):
                if gl[y] & (0x80 >> x) and gy + y < h * 8:
                    px[gy + y][xs + k * 8 + x] = cor
    return img[:8] + g.para_tiles(px, w, h)


_aplicar_antigo = aplicar


def aplicar(rom, original, montador, pf):
    _aplicar_antigo(rom, original, montador, pf)
    extra = [(i, lambda img, t=t: redesenhar_placar(img, t)) for i, t in PLACAR.items()]
    extra += [(i, lambda img, p=p: redesenhar_etiqueta(img, p)) for i, p in ETIQUETAS.items()]
    extra += [(i, lambda img, e=e: redesenhar_caixa(rom, pf, img, e)) for i, e in CAIXAS.items()]
    for idx, fazer in extra:
        novo = fazer(g.recurso(original, idx))
        a, raw = g.recurso_bruto(original, idx)
        n_cru = struct.unpack_from('>I', raw, 4)[0]
        comp = ecd.comprimir(novo, n_cru)
        assert ecd.descomprimir(comp) == novo
        end = montador.gravar_bruto(comp)
        struct.pack_into('<I', rom, g.PACOTE0 + 4 * idx, end - g.PACOTE0)
    print('títulos extras: %d gráficos' % len(extra))


# ---- rótulos de atributo (fonte em tiles 1527 + mapas SCR) ------------------
FONTE_ROT = 1527          # 32x2 tiles; carregada a partir do tile 128 da VRAM
BASE_ROT = 128
# sequências japonesas (índice de tile na VRAM) -> texto em inglês, nº de tiles
ROTULOS = [
    ([164, 167, 177, 178, 179], 'ACTIVE', 3),    # アクティブ
    ([171, 172, 173, 174], 'WEIGHT', 4),         # ウエイト
    ([160, 161, 162, 163], 'SLEEP', 3),          # スリープ
    ([160, 170, 162, 169], 'SPEED', 3),          # スピード
    ([164, 165, 166, 167], 'ATTACK', 3),         # アタック
    ([168, 162, 169], 'GUARD', 3),               # ガード
    ([175, 162, 176], 'SEARCH', 3),              # サーチ
]


def aplicar_rotulos(rom, original, montador):
    img = g.recurso(original, FONTE_ROT)
    w, h = g.dims(img)
    px = g.pixels(img)
    for x in range(w * 8):                 # limpa a fileira de kana (tiles 32-63)
        for y in range(8, 16):
            px[y][x] = 14
    novos = {}
    prox = 32
    for jp, texto, n in ROTULOS:
        tiles = list(range(prox, prox + n))
        prox += n
        novos[tuple(jp)] = [BASE_ROT + t for t in tiles]
        lw = fm.largura(texto)
        x0 = (tiles[0] - 32) * 8 + max(0, (n * 8 - lw) // 2)
        fm.desenhar(px, texto, x0, 8 + 1, 15)
    assert prox <= 64
    nova_img = img[:8] + g.para_tiles(px, w, h)
    _grava(rom, original, montador, FONTE_ROT, nova_img)
    # mapas SCR: troca as sequências preservando os bits de paleta/espelho
    trocados = 0
    for idx in range(g.QTD0):
        try:
            scr = g.recurso(original, idx)
        except Exception:
            continue
        if not scr or scr[:3] != b'SCR':
            continue
        ent = list(struct.unpack_from('<%dH' % ((len(scr) - 8) // 2), scr, 8))
        # Só mapas que são de fato painéis de atributo (têm os 7 rótulos). Em imagens
        # comuns (retratos, cenários) sequências de tiles iguais aparecem por acaso.
        presentes = sum(1 for jp in novos if any(
            all(ent[i + k] & 0x3FF == jp[k] for k in range(len(jp)))
            for i in range(len(ent) - len(jp) + 1)))
        if presentes < len(novos):
            continue
        mudou = False
        for jp, novos_t in novos.items():
            L = len(jp)
            for i in range(len(ent) - L + 1):
                if all(ent[i + k] & 0x3FF == jp[k] for k in range(L)):
                    for k in range(L):
                        t = novos_t[k] if k < len(novos_t) else BASE_ROT
                        ent[i + k] = (ent[i + k] & 0xFC00) | t
                    mudou = True
        if mudou:
            novo = scr[:8] + struct.pack('<%dH' % len(ent), *ent) + scr[8 + 2 * len(ent):]
            _grava(rom, original, montador, idx, novo)
            trocados += 1
    # tabelas sem compressão usadas pelos painéis pequenos (Catálogo, Trocar...)
    brutos = 0
    for a in range(0x144B00, 0x145800, 2):
        for jp, novos_t in novos.items():
            L = len(jp)
            if all(struct.unpack_from('<H', rom, a + 2 * k)[0] & 0x3FF == jp[k] for k in range(L)):
                for k in range(L):
                    v = struct.unpack_from('<H', rom, a + 2 * k)[0]
                    t = novos_t[k] if k < len(novos_t) else BASE_ROT
                    struct.pack_into('<H', rom, a + 2 * k, (v & 0xFC00) | t)
                brutos += 1
    print('rótulos de atributo: fonte redesenhada, %d mapas SCR e %d entradas de tabela alterados'
          % (trocados, brutos))


def _grava(rom, original, montador, idx, novo):
    a, raw = g.recurso_bruto(original, idx)
    n_cru = struct.unpack_from('>I', raw, 4)[0]
    comp = ecd.comprimir(novo, n_cru)
    assert ecd.descomprimir(comp) == novo
    end = montador.gravar_bruto(comp)
    struct.pack_into('<I', rom, g.PACOTE0 + 4 * idx, end - g.PACOTE0)


_aplicar_antigo2 = aplicar


def aplicar(rom, original, montador, pf):
    _aplicar_antigo2(rom, original, montador, pf)
    aplicar_rotulos(rom, original, montador)


# ---- abas do teclado de nome (recurso 2688: 6 abas de 32 px) -----------------
ABAS = {0: 'ACENT', 1: 'SIMB', 4: 'SPACE', 5: 'OK'}


def redesenhar_abas(img):
    from collections import Counter
    w, h = g.dims(img)
    px = g.pixels(img)
    for k, texto in ABAS.items():
        x0 = 32 * k
        for x in range(x0 + 1, x0 + 31):
            col = Counter(px[y][x] for y in range(1, 11) if px[y][x] not in (0, 1, 2))
            fundo = col.most_common(1)[0][0] if col else 5
            for y in range(1, 11):
                px[y][x] = fundo
        lw = fm.largura(texto)
        xs = x0 + 1 + (30 - lw) // 2
        fm.desenhar(px, texto, xs, 3, 1)
    return img[:8] + g.para_tiles(px, w, h)


_aplicar_antigo3 = aplicar


def aplicar(rom, original, montador, pf):
    _aplicar_antigo3(rom, original, montador, pf)
    _grava(rom, original, montador, 2688, redesenhar_abas(g.recurso(original, 2688)))
    print('abas do teclado redesenhadas')


# ---- carimbo do resultado (1721 vitória / 1727 derrota) ---------------------
# O carimbo na tela tem 96x64: em cima o bloco de tiles x0-11, embaixo x12-23.
CARIMBOS = {1721: 'VITÓRIA', 1727: 'DERROTA'}


def _nucleo_grande(texto, larg, alt):
    for fonte in ('Impact.ttf', 'Arial Narrow Bold Italic.ttf'):
        for tam in range(48, 8, -1):
            n = fg.nucleo(texto, fonte, tam, 999)
            if len(n) <= alt and len(n[0]) <= larg:
                return n
    raise ValueError(texto)


def redesenhar_carimbo(img, palavra):
    w, h = g.dims(img)
    px = g.pixels(img)
    comp = [px[y][0:96] for y in range(32)] + [px[y][96:192] for y in range(32)]
    # apaga o miolo (mantém borda externa e a linha da caixa)
    for y in range(3, 19):
        for x in range(3, 93):
            comp[y][x] = 0
    for y in range(23, 62):
        for x in range(3, 93):
            comp[y][x] = 0
    pequeno = fg.estilizar(texto_grosso('BBA OFICIAL', 88, 13), 88, 16, alinhar='centro',
                           contorno=11, degrade=(2,) * 15, brilho=None)
    for y in range(16):
        for x in range(88):
            if pequeno[y][x]:
                comp[3 + y][4 + x] = pequeno[y][x]
    n = _nucleo_grande(palavra, 84, 34)
    grande = fg.estilizar(n, 88, 38, alinhar='centro', contorno=11, degrade=(2,) * 40, brilho=None)
    for y in range(38):
        for x in range(88):
            if grande[y][x]:
                comp[23 + y][4 + x] = grande[y][x]
    for y in range(32):
        px[y][0:96] = comp[y]
        px[y][96:192] = comp[32 + y]
    return img[:8] + g.para_tiles(px, w, h)


_aplicar_antigo4 = aplicar


def aplicar(rom, original, montador, pf):
    _aplicar_antigo4(rom, original, montador, pf)
    for idx, palavra in CARIMBOS.items():
        _grava(rom, original, montador, idx, redesenhar_carimbo(g.recurso(original, idx), palavra))
    print('carimbos de resultado redesenhados')


# ---- "GREAT!!" (1600, miolo transparente) e título "Resultado" (1547) --------
def redesenhar_great(img):
    w, h = g.dims(img)
    px = g.pixels(img)
    W = 88
    n = None
    for fonte in ('Impact.ttf', 'Arial Narrow Bold Italic.ttf'):
        for tam in range(30, 8, -1):
            c = fg.nucleo('GREAT!!', fonte, tam, 999)
            if len(c) <= 14 and len(c[0]) <= W - 4:
                n = c
                break
        if n:
            break
    nh, nw = len(n), len(n[0])
    ox, oy = (W - nw) // 2, (16 - nh) // 2
    mask = [[0] * W for _ in range(16)]
    for y in range(nh):
        for x in range(nw):
            if n[y][x]:
                mask[oy + y][ox + x] = 1
    for y in range(16):
        for x in range(W):
            if mask[y][x]:
                px[y][x] = 0
            elif any(0 <= y + dy < 16 and 0 <= x + dx < W and mask[y + dy][x + dx]
                     for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                px[y][x] = 1
            else:
                px[y][x] = 10
    return img[:8] + g.para_tiles(px, w, h)


def redesenhar_resultado(img):
    w, h = g.dims(img)
    px = g.pixels(img)
    x0, x1, y0, y1 = 112, 209, 12, 24
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[y][x] in (5, 6, 7):
                px[y][x] = 3
    n = None
    for tam in range(20, 8, -1):
        c = fg.nucleo('Resultado', 'Arial Narrow Bold Italic.ttf', tam, 999)
        if len(c) <= 11 and len(c[0]) <= x1 - x0 - 2:
            n = c
            break
    oy = y0 + (y1 - y0 - len(n)) // 2
    ox = x0 + (x1 - x0 - len(n[0])) // 2
    for y in range(len(n)):
        for x in range(len(n[0])):
            if n[y][x]:
                px[oy + y][ox + x] = 7
    return img[:8] + g.para_tiles(px, w, h)


_aplicar_antigo5 = aplicar


def aplicar(rom, original, montador, pf):
    _aplicar_antigo5(rom, original, montador, pf)
    _grava(rom, original, montador, 1600, redesenhar_great(g.recurso(original, 1600)))
    _grava(rom, original, montador, 1547, redesenhar_resultado(g.recurso(original, 1547)))
    print('GREAT!! e título do resultado redesenhados')


# ---- medidor de lançamento (1640): "SHOOT!!" normal e "JUST!!" invertido -----
def redesenhar_medidor(img):
    w, h = g.dims(img)
    px = g.pixels(img)
    for y in range(9, 16):
        for x in range(176, 208):
            px[y][x] = 0
        for x in range(208, 248):
            px[y][x] = 2
    fm.desenhar(px, 'SHOOT!!', 176 + (32 - fm.largura('SHOOT!!')) // 2, 10, 2)
    fm.desenhar(px, 'JUST!!', 208 + (40 - fm.largura('JUST!!')) // 2, 10, 0)
    return img[:8] + g.para_tiles(px, w, h)


_aplicar_antigo6 = aplicar


def aplicar(rom, original, montador, pf):
    _aplicar_antigo6(rom, original, montador, pf)
    _grava(rom, original, montador, 1640, redesenhar_medidor(g.recurso(original, 1640)))
    print('medidor de lançamento redesenhado')


# ---- subtítulo da tela de título (gráfico 2741, sprites do recurso 2743) -----
# No japonês os 5 sprites do subtítulo (PAT sem compressão, posições absolutas na tela) deixam um
# buraco de 3 px entre o de 8 px (colunas de tile 0-4 em x 53-92) e o seguinte (colunas 5-8 em x 96):
# o "O Blader Mais Forte!", desenhado contínuo nas 16 colunas, saía partido ("O B lad er"). Os três
# sprites da direita vão 3 px para a esquerda e as 16 colunas viram uma faixa contínua (x 53-180).
SUBTITULO_SPRITES = 2743
SUBTITULO_X = ((0x62, 0x98, 0x95), (0x72, 0x80, 0x7D), (0x82, 0x60, 0x5D))   # (deslocamento, japonês, novo)


def aplicar_subtitulo(rom, original):
    a, raw = g.recurso_bruto(original, SUBTITULO_SPRITES)
    assert raw is None and bytes(original[a:a + 4]) == b'PAT\0'   # sem compressão: corrige no lugar
    for off, jp, novo in SUBTITULO_X:
        assert struct.unpack_from('<h', original, a + off)[0] == jp
        struct.pack_into('<h', rom, a + off, novo)


_aplicar_antigo7 = aplicar


def aplicar(rom, original, montador, pf):
    _aplicar_antigo7(rom, original, montador, pf)
    aplicar_subtitulo(rom, original)
