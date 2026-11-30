#!/usr/bin/env python3
"""Prova de conceito: fonte PT-BR + diálogo em meia largura.

Uso: python3 patch_fonte.py ROM_ORIGINAL.gba ROM_SAIDA.gba [--teste]

O que faz:
  1. Desenha glifos acentuados (á à â ã é ê í ó ô õ ú ç e maiúsculas)
     em espaços vazios da fonte de meia largura (8x12, 1bpp, 0x1B93AC).
  2. Muda o diálogo para o modo meia largura (8 px por letra em vez de 16):
     0x08032828  movs r2,#0 -> movs r2,#1
  3. Aumenta o buffer de linha na pilha de 13 para 31 caracteres:
     0x08032774  sub sp,#0x24 -> sub sp,#0x48
     0x08032830  add sp,#0x24 -> add sp,#0x48
  4. (--teste) Reescreve algumas falas no lugar, para conferir no emulador.

A ROM original nunca é alterada.
"""
import struct
import sys

HALF_FONT = 0x1B93AC
ESPACO = 0x8151        # glifo vazio de 8 px (0x8140 fica reservado: o jogo usa para limpar)
# Pontuação ASCII que o Python não converte para um glifo existente.
EXTRAS = {'-': 0x817C, "'": 0x8166, '"': 0x8168, '~': 0x8160, '“': 0x8167, '”': 0x8168,
          '‘': 0x8165, '’': 0x8166}

# Letra -> código Shift-JIS de 2 bytes usado no texto.
# Letras e números normais usam o próprio Shift-JIS de largura cheia (Ａ, ａ, ０...),
# que no modo meia largura são desenhados com 8 px.
ACENTOS = {
    'á': 0x8182, 'à': 0x8183, 'â': 0x8184, 'ã': 0x8185, 'é': 0x8186,
    'ê': 0x8187, 'í': 0x8188, 'ó': 0x8189, 'ô': 0x818A, 'õ': 0x818B,
    'ú': 0x818C, 'ç': 0x818D, 'ü': 0x818E,
    'Á': 0x819A, 'À': 0x819B, 'Â': 0x819C, 'Ã': 0x819D, 'É': 0x819E,
    'Ê': 0x819F, 'Í': 0x81A0, 'Ó': 0x81A1, 'Ô': 0x81A2, 'Õ': 0x81A3,
    'Ú': 0x81A4, 'Ç': 0x81A5,
}
BASE = {'á': 'a', 'à': 'a', 'â': 'a', 'ã': 'a', 'é': 'e', 'ê': 'e', 'í': 'i',
        'ó': 'o', 'ô': 'o', 'õ': 'o', 'ú': 'u', 'ç': 'c', 'ü': 'u'}
MARCA = {'á': 'agudo', 'à': 'grave', 'â': 'circ', 'ã': 'til', 'é': 'agudo',
         'ê': 'circ', 'í': 'agudo', 'ó': 'agudo', 'ô': 'circ', 'õ': 'til',
         'ú': 'agudo', 'ç': 'cedilha', 'ü': 'trema'}
for k in list(BASE):
    if k != 'ü':
        BASE[k.upper()] = BASE[k].upper()
        MARCA[k.upper()] = MARCA[k]

# Acentos em 2 linhas: deslocamentos de coluna relativos ao centro da letra.
FORMAS = {
    'agudo': [[1], [0]],
    'grave': [[-1], [0]],
    'circ':  [[0], [-1, 1]],
    'til':   [[-1, 0, 2], [-2, 1]],
    'trema': [[], [-1, 1]],
}


def sjis_index(code):
    """Mesma conta da rotina 0x0800AA58 (índice do glifo na fonte)."""
    hi, lo = code >> 8, code & 0xFF
    if hi > 0xDF:
        hi -= 0x43
    elif hi > 0x87:
        hi -= 3
    hi -= 0x81
    if lo >= 0x80:
        lo -= 1
    return hi * 3 * 64 - 0x40 + lo - hi * 4


def char_code(ch):
    """Converte um caractere do texto traduzido no código que o jogo lê."""
    if ch in ACENTOS:
        return ACENTOS[ch]
    if ch == ' ':
        return ESPACO
    if ch in EXTRAS:
        return EXTRAS[ch]
    b = ch.encode('shift_jis') if ord(ch) > 0x7F else \
        chr(ord(ch) + 0xFEE0).encode('shift_jis')   # ASCII -> largura cheia
    return b[0] << 8 | b[1]


def get_glyph(rom, code):
    i = HALF_FONT + sjis_index(code) * 12
    return list(rom[i:i + 12])


def put_glyph(rom, code, rows):
    i = HALF_FONT + sjis_index(code) * 12
    rom[i:i + 12] = bytes(rows)


def build_accented(rom, ch):
    base = get_glyph(rom, char_code(BASE[ch]))
    cols = [x for x in range(8) if any(r & (0x80 >> x) for r in base)]
    centro = (min(cols) + max(cols) + 1) // 2
    marca = MARCA[ch]
    g = base[:]
    if marca == 'cedilha':
        g[11] = 0x80 >> centro
        return g
    maiuscula = ch.isupper()
    if maiuscula:
        # A letra ocupa as linhas 1..10. Remove uma linha repetida (traço reto)
        # para ela caber em 2..10 e deixar 0..1 livres para o acento.
        corpo = g[1:11]
        for y in range(1, len(corpo) - 1):
            if corpo[y] == corpo[y + 1]:
                del corpo[y]
                break
        else:
            del corpo[0]
        g = [0, 0] + corpo + [0]
        linhas = (0, 1)
    else:
        if BASE[ch] == 'i':
            g[4] = 0             # tira o pingo do i
        linhas = (2, 3)
    for y, desloc in zip(linhas, FORMAS[marca]):
        for dx in desloc:
            x = centro + dx
            if 0 <= x < 8:
                g[y] |= 0x80 >> x
    return g


def encode_text(texto):
    """Texto com tags <n> <p> <w> -> bytes do jogo (sem cabeçalho FF/EE)."""
    out = bytearray()
    i = 0
    tags = {'<n>': b'KK', '<p>': b'PP', '<w>': b'WW'}
    while i < len(texto):
        for t, b in tags.items():
            if texto.startswith(t, i):
                out += b
                i += len(t)
                break
        else:
            c = char_code(texto[i])
            out += bytes([c >> 8, c & 0xFF])
            i += 1
    return bytes(out)


def patch_code(rom):
    def troca(off, antes, depois):
        assert rom[off:off + 2] == bytes.fromhex(antes), hex(off)
        rom[off:off + 2] = bytes.fromhex(depois)
    # Modo meia largura GLOBAL: em 0x0800AD8E, "bne" vira "b". Toda letra com
    # código 0x81xx-0x87xx passa a usar a fonte 8x12; kanji seguem largos.
    troca(0xAD8E, '0dd1', '0de0')
    troca(0x32828, '0022', '0122')   # movs r2,#1  (diálogo em meia largura)
    troca(0x32774, '89b0', '92b0')   # sub sp,#0x48
    troca(0x32830, '09b0', '12b0')   # add sp,#0x48
    # Caixa de diálogo com retrato (0x0801E8DC): o buffer de linha na pilha
    # tinha 0x1C bytes (13 letras). Sobe para 0x58 bytes (44 letras).
    troca(0x1E8E6, '89b0', '98b0')   # sub sp,#0x60
    troca(0x1EB0A, '09b0', '18b0')   # add sp,#0x60


CODIGO_NOVO = 0x33A000      # espaço livre entre o fim dos dados e o texto novo


def thumb_bl(origem, destino):
    off = destino - (origem + 4)
    assert -0x400000 <= off < 0x400000
    hi = 0xF000 | ((off >> 12) & 0x7FF)
    lo = 0xF800 | ((off >> 1) & 0x7FF)
    return bytes([hi & 0xFF, hi >> 8, lo & 0xFF, lo >> 8])


def patch_espaco_largo(rom):
    """O jogo limpa caixas DESENHANDO strings de '　' (0x8140). Com a meia largura
    global, cada '　' ocupava 1 tile e só metade da linha era limpa.
    Gancho em 0x0800AC44 (rotina de glifo meia largura, chamada só por 0x0800AD68,
    onde r4 = slot de texto): se o caractere é 0x8140 E o texto foi pedido no modo
    largo original ([r4+0x14] == 0), desenha largo como antes."""
    gancho = 0x08000000 + CODIGO_NOVO
    c = bytes.fromhex(
        '0648'   # ldr   r0,[pc,#0x18]  -> 0x4081 (bytes 81 40)
        '8142'   # cmp   r1,r0
        '06d1'   # bne   normal
        '1420'   # movs  r0,#0x14
        '205e'   # ldrsh r0,[r4,r0]     modo pedido pelo chamador
        '0028'   # cmp   r0,#0
        '02d1'   # bne   normal
        'ff20'   # movs  r0,#0xff       -> "bls" não salta: glifo largo
        '8728'   # cmp   r0,#0x87
        '7047'   # bx    lr
        'ff20'   # normal: movs r0,#0xff
        '0840'   # ands  r0,r1
        '8728'   # cmp   r0,#0x87
        '7047'   # bx    lr
        '8140 0000')  # literal 0x00004081
    rom[CODIGO_NOVO:CODIGO_NOVO + len(c)] = c
    assert rom[0xAC44:0xAC4C] == bytes.fromhex('ff20 0840 8728 04d9')
    rom[0xAC44:0xAC48] = thumb_bl(0x0800AC44, gancho)
    rom[0xAC48:0xAC4A] = bytes.fromhex('c046')   # nop (mov r8,r8); "bls" em 0xAC4A fica


def write_in_place(rom, off, texto):
    """Troca uma fala sem mover nada. Precisa caber no espaço original."""
    assert rom[off:off + 2] == b'FF', hex(off)
    end = rom.index(b'EE', off + 4)
    while (end - off) % 2:
        end = rom.index(b'EE', end + 1)
    novo = encode_text(texto)
    espaco = end - (off + 4)
    if len(novo) > espaco:
        raise ValueError(f'{hex(off)}: {len(novo)} bytes, cabe {espaco}')
    rom[off + 4:end + 2] = novo + b'EE' + b'\x00' * (espaco - len(novo))


FRASE_TESTE = ['Olá! Ação, pão, você.', 'ÁÉÍÓÚ ÂÊÔ ÃÕ Ç à ü 123']


def fill_all_dialogue(rom):
    """Coloca a frase de teste em TODAS as falas, cortada ao espaço de cada uma."""
    import re
    n = 0
    for m in re.finditer(rb'FF[\x00-\x0f]\x00', bytes(rom)):
        off = m.start()
        if not (0x320000 <= off < 0x33A000):
            continue
        try:
            end = rom.index(b'EE', off + 4)
        except ValueError:
            continue
        espaco = (end - off - 4) // 2      # em caracteres
        if espaco < 3:
            continue
        l1, l2 = FRASE_TESTE
        texto = l1[:espaco - 1] if espaco <= len(l1) + 1 else \
            l1 + '<n>' + l2[:espaco - len(l1) - 2]
        texto += '<w>'
        try:
            write_in_place(rom, off, texto)
            n += 1
        except (ValueError, AssertionError):
            pass
    return n


def reticencias_na_base(rom):
    """No japonês as reticências ficam no meio da altura; em português, na base
    (mesma altura do ponto final, linhas 9-10)."""
    tres = [0] * 9 + [0b11011011, 0b11011011, 0]
    dois = [0] * 9 + [0b01100110, 0b01100110, 0]
    put_glyph(rom, 0x8163, tres)   # …
    put_glyph(rom, 0x8164, dois)   # ‥


def aplicar_tudo(rom):
    """Glifos acentuados + patches de código (meia largura e buffer)."""
    for ch in ACENTOS:
        put_glyph(rom, ACENTOS[ch], build_accented(rom, ch))
    reticencias_na_base(rom)
    patch_code(rom)
    patch_espaco_largo(rom)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    rom = bytearray(open(src, 'rb').read())
    aplicar_tudo(rom)
    if '--teste' in sys.argv:
        print('falas de teste escritas:', fill_all_dialogue(rom))
    open(dst, 'wb').write(rom)
    print('ROM gerada:', dst)


if __name__ == '__main__':
    main()
