#!/usr/bin/env python3
"""Copia a coluna 'portugues' dos lotes (traducao/lotes/lote_*.tsv) para script.tsv.
Uso: python3 juntar_lotes.py   (rodar de dentro de traducao/)"""
import csv
import glob

trad = {}
for arq in sorted(glob.glob('lotes/lote_*.tsv')):
    with open(arq, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            if (row.get('portugues') or '').strip(' \t\r\n'):
                trad[row['id']] = row['portugues'].strip(' \t\r\n')

with open('script.tsv', encoding='utf-8') as f:
    rows = list(csv.DictReader(f, delimiter='\t'))
n = 0
for r in rows:
    if r['id'] in trad:
        r['portugues'] = trad[r['id']]
        n += 1
with open('script.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['id', 'japones', 'portugues', 'notas'],
                       delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('%d de %d falas com tradução em script.tsv' % (n, len(rows)))
