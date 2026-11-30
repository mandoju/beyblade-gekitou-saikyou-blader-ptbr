#!/usr/bin/env python3
"""Formato de compressão "ECD" do jogo (descompressor em 0x08004F8C).

Cabeçalho (16 bytes, inteiros big-endian):
  'ECD' + flag(1) | n_cru (u32) | tam_payload (u32) | tam_saida (u32)
Payload: os primeiros n_cru bytes são copiados sem compressão; o resto é LZSS
(Okumura): janela de 1024 bytes iniciada com zeros, posição inicial 0x3BE;
byte de flags lido do bit 0 para cima; bit 1 = literal; bit 0 = referência de
2 bytes: pos = b1 | (b2 & 0xC0) << 2, tamanho = (b2 & 0x3F) + 3.
"""
import struct

N = 1024
F = 0x3F + 3          # 66
INICIO = N - F        # 0x3BE


def eh_ecd(dados):
    return dados[:3] == b'ECD'


def descomprimir(dados):
    assert dados[:3] == b'ECD', dados[:4]
    n_cru, tam_payload, tam_saida = struct.unpack_from('>III', dados, 4)
    p = 16
    out = bytearray(dados[p:p + n_cru])
    p += n_cru
    fim = 16 + tam_payload
    jan = bytearray(N)
    r = INICIO
    flags = 0
    while p < fim:
        flags >>= 1
        if not flags & 0x100:
            flags = 0xFF00 | dados[p]
            p += 1
            if p >= fim:
                break
        if flags & 1:
            c = dados[p]
            p += 1
            out.append(c)
            jan[r] = c
            r = (r + 1) & (N - 1)
        else:
            if p + 1 >= fim:
                break
            b1, b2 = dados[p], dados[p + 1]
            p += 2
            pos = b1 | ((b2 & 0xC0) << 2)
            for k in range((b2 & 0x3F) + 3):
                c = jan[(pos + k) & (N - 1)]
                out.append(c)
                jan[r] = c
                r = (r + 1) & (N - 1)
    return bytes(out[:tam_saida]) if tam_saida else bytes(out)


def comprimir(dados, n_cru=8):
    """Gera um ECD compatível (busca gulosa simples)."""
    cru = dados[:n_cru]
    src = dados[n_cru:]
    jan = bytearray(N)
    r = INICIO
    corpo = bytearray()
    i = 0
    while i < len(src):
        flag_pos = len(corpo)
        corpo.append(0)
        flags = 0
        for bit in range(8):
            if i >= len(src):
                break
            # procura a maior ocorrência na janela (inclui sobreposição com o que
            # está sendo escrito, como o descompressor permite)
            melhor_len, melhor_pos = 0, 0
            maxlen = min(F, len(src) - i)
            if maxlen >= 3:
                for pos in range(N):
                    if (pos - r) % N < 0:   # nunca acontece; mantido simples
                        continue
                    l = 0
                    while l < maxlen:
                        q = (pos + l) & (N - 1)
                        # byte que estará na janela na hora da cópia
                        d_rel = (q - r) & (N - 1)
                        if d_rel < l:
                            c = src[i + d_rel]
                        else:
                            c = jan[q]
                        if c != src[i + l]:
                            break
                        l += 1
                    if l > melhor_len:
                        melhor_len, melhor_pos = l, pos
                        if l == maxlen:
                            break
            if melhor_len >= 3:
                corpo.append(melhor_pos & 0xFF)
                corpo.append(((melhor_pos >> 2) & 0xC0) | (melhor_len - 3))
                n = melhor_len
            else:
                flags |= 1 << bit
                corpo.append(src[i])
                n = 1
            for k in range(n):
                jan[r] = src[i + k]
                r = (r + 1) & (N - 1)
            i += n
        corpo[flag_pos] = flags
    payload = bytes(cru) + bytes(corpo)
    return b'ECD\x01' + struct.pack('>III', n_cru, len(payload), len(dados)) + payload
