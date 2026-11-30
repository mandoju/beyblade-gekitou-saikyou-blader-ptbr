#!/usr/bin/env python3
"""Valida as traduções (limites de linha, tags, letras com glifo, regra de tempo).

Uso: python3 check.py   (precisa da ROM japonesa, como o build.py)
"""
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
TRAD = os.path.join(RAIZ, 'traducao')
F = os.path.join(TRAD, 'ferramentas')
passos = [
    [sys.executable, '-I', os.path.join(F, 'juntar_lotes.py')],
    [sys.executable, '-I', os.path.join(F, 'juntar_sistema.py')],
    [sys.executable, '-I', os.path.join(F, 'validar.py'), 'script.tsv'],
    [sys.executable, '-I', os.path.join(F, 'sistema.py'), 'validar', 'sistema.tsv'],
]
falhou = False
for p in passos:
    print('>>', os.path.basename(p[2]), *p[3:])
    r = subprocess.run(p, cwd=TRAD)
    falhou |= r.returncode != 0
print('\nFALHOU' if falhou else '\nTudo OK')
sys.exit(1 if falhou else 0)
