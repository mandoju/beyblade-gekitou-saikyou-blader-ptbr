#!/usr/bin/env python3
"""Textos de sistema (nomes, peças, menus, mensagens) fora dos pacotes de falas.

São strings Shift-JIS terminadas em 0, quase todas em 0x41000-0x48000, que o código
acessa por PONTEIRO ABSOLUTO (tabelas e pools de constantes). Para traduzir, a gente
grava a string nova no espaço livre e troca todos os ponteiros que apontavam para ela.

Uso:
  python3 sistema.py extrair ROM_ORIGINAL.gba sistema.tsv

A montagem é feita pelo texto.py (montar ... --sistema sistema.tsv).

Colunas do TSV:
  id        endereço da string (hex)
  japones   texto original
  portugues tradução (vazio = mantém o japonês)
  limite    máximo de letras (largura que o japonês ocupava: kana/kanji = 2, ASCII = 1)
  ponteiros quantos ponteiros apontam para ela (0 = só dá para gravar no lugar)
"""
import csv
import re
import struct
import sys

BLOCOS = [(0x41000, 0x48000), (0x132460, 0x132470), (0x1443D0, 0x1443F0),
          (0x145290, 0x1452F0)]
JP = re.compile(r'[ぁ-んァ-ヶ一-龥ー]')


def u32(rom, a):
    return struct.unpack_from('<I', rom, a)[0]


def mapa_ponteiros(rom, fim=0x31CD4C):
    """endereço -> lista de posições de u32 que apontam para ele (só nos BLOCOS)."""
    refs = {}
    for j in range(0, fim, 4):
        v = u32(rom, j) - 0x08000000
        if any(a <= v < b for a, b in BLOCOS):
            refs.setdefault(v, []).append(j)
    return refs


def _sjis_com_tags(raw):
    """Decodifica Shift-JIS; pares que o Python não conhece viram <sj:XXXX>."""
    out, i = '', 0
    while i < len(raw):
        c = raw[i]
        if 0x81 <= c <= 0x9F or 0xE0 <= c <= 0xEF:
            par = raw[i:i + 2]
            try:
                out += par.decode('shift_jis')
            except UnicodeDecodeError:
                out += '<sj:%s>' % par.hex()
            i += 2
        else:
            out += chr(c) if 0x20 <= c < 0x7F else '\x00'
            i += 1
    return out


def _decodifica(rom, a):
    e = rom.index(b'\0', a)
    raw = bytes(rom[a:e])
    t = _sjis_com_tags(raw)
    if '\x00' in t:
        return None, None, e
    if JP.search(t) and not re.search(r'[\x00-\x1f]', t):
        return raw, t, e
    return None, None, e


def strings(rom, refs=None):
    """Gera (endereço, bytes, texto) das strings japonesas nos BLOCOS.
    Além da varredura sequencial, todo endereço apontado por ponteiro vira candidato
    (a varredura pode começar no meio de dados e pular uma string)."""
    if refs is None:
        refs = mapa_ponteiros(rom)
    achadas = {}
    for ini, fim in BLOCOS:
        a = ini
        while a < fim:
            if rom[a] == 0:
                a += 1
                continue
            raw, t, e = _decodifica(rom, a)
            if raw:
                achadas[a] = (raw, t)
            a = e + 1
    for a in refs:
        if a not in achadas and rom[a] != 0:
            raw, t, _ = _decodifica(rom, a)
            # ignora ponteiros para o meio de uma string já achada
            if raw and not any(b < a < b + len(r) for b, (r, _) in achadas.items()):
                achadas[a] = (raw, t)
    for a in sorted(achadas):
        yield a, achadas[a][0], achadas[a][1]


def largura(t):
    return sum(1 if ord(c) < 0x80 else 2 for c in t)


def extrair(rom, saida):
    refs = mapa_ponteiros(rom)
    n = 0
    with open(saida, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['id', 'japones', 'portugues', 'limite', 'ponteiros'])
        for a, raw, t in strings(rom, refs):
            nref = len(refs.get(a, []))
            # Strings sem ponteiro no meio de outra (sufixos) também entram: são
            # gravadas no lugar.
            w.writerow(['%06x' % a, t, '', largura(t), nref])
            n += 1
    print('%d strings de sistema extraídas para %s' % (n, saida))


def codificar_tags(pt, codificar_char):
    out = b''
    for parte in re.split(r'(<sj:[0-9a-f]{4}>)', pt):
        if parte.startswith('<sj:'):
            out += bytes.fromhex(parte[4:8])
        else:
            out += b''.join(struct.pack('>H', codificar_char(c)) for c in parte)
    return out


def aplicar(rom, original, tsv, montador, codificar_char):
    """Grava as traduções. `original` é a ROM sem alterações (para achar ponteiros)."""
    refs = mapa_ponteiros(original)
    origs = {a: raw for a, raw, _ in strings(original, refs)}
    movidas = no_lugar = 0
    avisos = []
    with open(tsv, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            pt = row.get('portugues') or ''
            if not pt.strip(' \t\r\n'):
                continue
            pt = pt.rstrip('\r\n')
            if pt == '<vazio>':
                pt = ''
            a = int(row['id'], 16)
            dados = codificar_tags(pt, codificar_char) + b'\0\0'
            if len(re.sub(r'<sj:....>', 'X', pt)) > int(row['limite']):
                avisos.append('%s: %d letras (limite %s): %s' % (row['id'], len(pt), row['limite'], pt))
            if refs.get(a):
                novo = montador.gravar_bruto(dados)
                for j in refs[a]:
                    struct.pack_into('<I', rom, j, 0x08000000 + novo)
                movidas += 1
            else:
                espaco = len(origs[a]) + 1
                if len(dados) > espaco:
                    avisos.append('%s: sem ponteiro e não cabe no lugar (%d > %d bytes)'
                                  % (row['id'], len(dados), espaco))
                    continue
                rom[a:a + espaco] = dados + b'\0' * (espaco - len(dados))
                no_lugar += 1
    for x in avisos:
        print('AVISO sistema', x)
    print('sistema: %d strings realocadas, %d gravadas no lugar' % (movidas, no_lugar))


def validar(tsv):
    """Confere limite de largura e letras disponíveis na fonte."""
    import os
    import importlib.util
    aqui = os.path.dirname(os.path.abspath(__file__))
    sp = importlib.util.spec_from_file_location('patch_fonte', os.path.join(aqui, 'patch_fonte.py'))
    pf = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(pf)
    sr = importlib.util.spec_from_file_location('rom_base', os.path.join(aqui, 'rom_base.py'))
    rom_base = importlib.util.module_from_spec(sr)
    sr.loader.exec_module(rom_base)
    rom = bytearray(open(rom_base.caminho(), 'rb').read())
    pf.aplicar_tudo(rom)
    n = ruins = 0
    with open(tsv, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            pt = (row.get('portugues') or '').rstrip('\r\n')
            if not pt.strip(' \t'):
                continue
            n += 1
            if pt == '<vazio>':
                continue
            erros = []
            if len(re.sub(r'<sj:....>', 'X', pt)) > int(row['limite']):
                erros.append('%d letras, limite %s' % (len(pt), row['limite']))
            semtag = re.sub(r'<sj:[0-9a-f]{4}>', '', pt)
            if '<' in semtag or '>' in semtag or '\t' in pt:
                erros.append('não use tags nem < > (só <sj:XXXX>)')
            for ch in sorted(set(semtag)):
                if ch in (' ', '　'):
                    continue
                try:
                    if not any(pf.get_glyph(rom, pf.char_code(ch))):
                        erros.append('letra sem glifo: %r' % ch)
                except Exception:
                    erros.append('letra sem glifo: %r' % ch)
            if erros:
                ruins += 1
                print('%s: %s  [%s]' % (row['id'], '; '.join(erros), pt))
    print('--- %d traduzidas, %d com erro' % (n, ruins))
    sys.exit(1 if ruins else 0)


if __name__ == '__main__':
    if sys.argv[1] == 'extrair':
        extrair(bytearray(open(sys.argv[2], 'rb').read()), sys.argv[3])
    elif sys.argv[1] == 'validar':
        validar(sys.argv[2])
    else:
        sys.exit(__doc__)
