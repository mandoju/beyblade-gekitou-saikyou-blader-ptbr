#!/usr/bin/env python3
"""Busca automática dos textos de sistema que deixam a tela Shooter branca.

Liga as traduções de sistema em ordem (busca binária pelo menor prefixo que trava);
o último texto do prefixo é um culpado. Reverte e repete até a tela ficar ok.
Uso (de dentro de traducao/): python3 ferramentas/cacar_culpado.py CORE.dylib SAVE.sav
"""
import csv
import os
import sys
import tempfile
import importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))


def mod(n):
    s = importlib.util.spec_from_file_location(n, os.path.join(AQUI, n + '.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


tx = mod('texto')
sis = mod('sistema')
ts = mod('teste_shooter')
ORIG = mod('rom_base').caminho()
core, sav = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp()

original = open(ORIG, 'rb').read()
base = bytearray(original)
tx.montar(base, 'script.tsv')            # falas + fonte (sem sistema/títulos)
livre_base = None

rows = list(csv.DictReader(open('sistema.tsv', encoding='utf-8'), delimiter='\t'))
cols = list(rows[0].keys())
trad = [r for r in rows if (r['portugues'] or '').strip(' ')]
print('%d textos de sistema traduzidos' % len(trad))


def montar_com(ids):
    rom = bytearray(base)
    m = tx.Montador.__new__(tx.Montador)
    m.rom = rom
    m.livre = 0x380000
    p = os.path.join(tmp, 's.tsv')
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
        w.writeheader()
        for r in rows:
            r2 = dict(r)
            if r['id'] not in ids:
                r2['portugues'] = ''
            w.writerow(r2)
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        sis.aplicar(rom, original, p, m, tx.pf.char_code)
    out = os.path.join(tmp, 'r.gba')
    open(out, 'wb').write(rom)
    return out


def branca(ids):
    b, f = ts.testar(core, sav, montar_com(ids))
    return b


ordem = [r['id'] for r in trad]
excluidos = []
ativos = list(ordem)
assert branca(set(ativos)), 'com tudo ligado a tela não ficou branca?'
while branca(set(ativos)):
    lo, hi = 1, len(ativos)            # menor k com prefixo[:k] branco
    while lo < hi:
        mid = (lo + hi) // 2
        if branca(set(ativos[:mid])):
            hi = mid
        else:
            lo = mid + 1
    culpado = ativos[lo - 1]
    r = next(x for x in rows if x['id'] == culpado)
    print('CULPADO: %s  %s  ->  %r' % (culpado, r['japones'], r['portugues']), flush=True)
    excluidos.append(culpado)
    ativos.remove(culpado)
print('Sem esses %d, a tela abre: %s' % (len(excluidos), excluidos))
