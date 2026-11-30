#!/usr/bin/env python3
"""Cria e aplica patches no formato BPS (o mesmo do Flips e do Rom Patcher JS).

Uso:
  python3 bps.py criar  ORIGINAL.gba TRADUZIDA.gba SAIDA.bps
  python3 bps.py aplicar ORIGINAL.gba PATCH.bps SAIDA.gba

O codificador usa só SourceRead (trechos iguais na mesma posição) e TargetRead
(bytes novos). É simples, mas para uma tradução (ROM do mesmo tamanho, mudanças
em blocos) o patch fica pequeno.
"""
import sys
import zlib


def _num(n):
    out = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return bytes(out)
        out.append(x)
        n -= 1


def _ler_num(dados, i):
    n, shift = 0, 1
    while True:
        x = dados[i]
        i += 1
        n += (x & 0x7F) * shift
        if x & 0x80:
            return n, i
        shift <<= 7
        n += shift


def _u32(n):
    return n.to_bytes(4, 'little')


def criar(origem, destino, metadados=b''):
    out = bytearray(b'BPS1')
    out += _num(len(origem)) + _num(len(destino)) + _num(len(metadados)) + metadados
    i, n = 0, len(destino)
    MIN_IGUAL = 8   # trechos iguais curtos saem mais baratos como TargetRead
    while i < n:
        # trecho igual à origem na mesma posição
        j = i
        while j < n and j < len(origem) and origem[j] == destino[j]:
            j += 1
        if j - i >= MIN_IGUAL or j == n:
            if j > i:
                out += _num(((j - i) - 1) << 2 | 0)   # SourceRead
            i = j
            continue
        # trecho diferente: vai até achar MIN_IGUAL bytes iguais seguidos
        j = i
        while j < n:
            k = j
            while k < n and k < len(origem) and origem[k] == destino[k] and k - j < MIN_IGUAL:
                k += 1
            if k - j >= MIN_IGUAL or k == n:
                break
            j = k + 1
        out += _num(((j - i) - 1) << 2 | 1) + destino[i:j]   # TargetRead
        i = j
    out += _u32(zlib.crc32(origem)) + _u32(zlib.crc32(destino))
    out += _u32(zlib.crc32(out))
    return bytes(out)


def aplicar(origem, patch):
    if patch[:4] != b'BPS1':
        raise ValueError('não é um patch BPS')
    if zlib.crc32(patch[:-4]) != int.from_bytes(patch[-4:], 'little'):
        raise ValueError('patch corrompido (CRC32 do patch)')
    if zlib.crc32(origem) != int.from_bytes(patch[-12:-8], 'little'):
        raise ValueError('ROM de origem errada (CRC32 não confere)')
    i = 4
    tam_o, i = _ler_num(patch, i)
    tam_d, i = _ler_num(patch, i)
    tam_m, i = _ler_num(patch, i)
    i += tam_m
    dest = bytearray(tam_d)
    pos = src_rel = dst_rel = 0
    fim = len(patch) - 12
    while i < fim:
        dado, i = _ler_num(patch, i)
        modo, tam = dado & 3, (dado >> 2) + 1
        if modo == 0:
            dest[pos:pos + tam] = origem[pos:pos + tam]
        elif modo == 1:
            dest[pos:pos + tam] = patch[i:i + tam]
            i += tam
        else:
            d, i = _ler_num(patch, i)
            d = -(d >> 1) if d & 1 else d >> 1
            if modo == 2:
                src_rel += d
                for _ in range(tam):
                    dest[pos] = origem[src_rel]
                    pos += 1
                    src_rel += 1
                continue
            dst_rel += d
            for _ in range(tam):
                dest[pos] = dest[dst_rel]
                pos += 1
                dst_rel += 1
            continue
        pos += tam
    if zlib.crc32(dest) != int.from_bytes(patch[-8:-4], 'little'):
        raise ValueError('resultado com CRC32 errado')
    return bytes(dest)


def main():
    if len(sys.argv) != 5 or sys.argv[1] not in ('criar', 'aplicar'):
        sys.exit(__doc__)
    a = open(sys.argv[2], 'rb').read()
    b = open(sys.argv[3], 'rb').read()
    r = criar(a, b) if sys.argv[1] == 'criar' else aplicar(a, b)
    open(sys.argv[4], 'wb').write(r)
    print('gerado:', sys.argv[4], len(r), 'bytes')


if __name__ == '__main__':
    main()
