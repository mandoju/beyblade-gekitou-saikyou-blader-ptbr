#!/usr/bin/env python3
"""Copia a coluna 'portugues' de lotes_sistema/*.tsv para sistema.tsv (rodar em traducao/)."""
import csv
import glob

trad = {}
for arq in sorted(glob.glob('lotes_sistema/*.tsv')):
    with open(arq, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            pt = (row.get('portugues') or '').rstrip('\r\n')
            if pt.strip(' \t'):
                trad[row['id']] = pt
with open('sistema.tsv', encoding='utf-8') as f:
    rows = list(csv.DictReader(f, delimiter='\t'))
n = 0
for r in rows:
    if r['id'] in trad:
        r['portugues'] = trad[r['id']]
        n += 1
with open('sistema.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['id', 'japones', 'portugues', 'limite', 'ponteiros'],
                       delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('%d de %d strings de sistema com tradução' % (n, len(rows)))
