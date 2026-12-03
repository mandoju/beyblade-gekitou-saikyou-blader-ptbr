#!/usr/bin/env python3
"""Valida traduções de um TSV (colunas: id, japones, portugues).

Uso: python3 validar.py arquivo.tsv [ROM_ORIGINAL.gba]

Confere, para cada fala com 'portugues' preenchido:
  - as mesmas tags <rosto:N>, <espera:N>, <N1>/<N2> do japonês, na mesma ordem;
  - termina do mesmo jeito que o japonês (com <w> ou sem);
  - no máximo 22 letras por linha (<N1>/<N2> contam como 8);
  - no máximo 2 linhas por página (um único <n> entre dois <p>);
  - <rosto:N> só no começo da linha (depois de texto, estragaria a fala da história);
  - só letras que existem na fonte.
Sai com código 1 se houver erro.
"""
import csv
import os
import re
import sys
import importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('texto', os.path.join(AQUI, 'texto.py'))
tx = importlib.util.module_from_spec(_s)
_s.loader.exec_module(tx)
pf = tx.pf

_rb = importlib.util.spec_from_file_location('rom_base', os.path.join(AQUI, 'rom_base.py'))
rom_base = importlib.util.module_from_spec(_rb)
_rb.loader.exec_module(rom_base)
ROM_PADRAO = rom_base.caminho()
TAG = re.compile(r'<[^>]+>')
FIXAS = re.compile(r'<(?:rosto|espera|rosto_hex|espera_hex|N\d)[^>]*>')


def visivel_tempo(s):
    return len(TAG.sub('', re.sub(r'<N\d>', 'X' * 6, s.replace('∝', ''))))


def validar(rom, jp, pt):
    erros = []
    if FIXAS.findall(jp) != FIXAS.findall(pt):
        erros.append('tags <rosto>/<espera>/<N1> diferentes do japonês: %s'
                     % ' '.join(FIXAS.findall(jp)))
    if jp.endswith('<w>') != pt.endswith('<w>'):
        erros.append('final diferente do japonês (com/sem <w>)')
    for pagina in pt.split('<p>'):
        linhas = pagina.split('<n>')
        if len(linhas) > 2:
            erros.append('página com %d linhas (máx. 2): %s' % (len(linhas), TAG.sub('', pagina)))
        for l in linhas:
            vis = TAG.sub('', re.sub(r'<N\d>', 'X' * 8, l))
            if len(vis) > tx.LIMITE_LINHA:
                erros.append('linha com %d letras (máx. %d): "%s"' % (len(vis), tx.LIMITE_LINHA, vis))
            # StoryMsg_WriteLine: linha > 13 letras passa do buf[28] e cobre as saídas do rosto;
            # um <rosto> depois de texto na mesma linha apagaria o fim dela (docs/NOTAS_BEYBLADE.md)
            m = re.search(r'<rosto', l)
            if m and TAG.sub('', l[:m.start()]).strip():
                erros.append('<rosto> no meio da linha (só no começo): "%s"' % TAG.sub('', l))
    for ch in sorted(set(TAG.sub('', pt))):
        if ch in (' ', '　'):
            continue
        try:
            if not any(pf.get_glyph(rom, pf.char_code(ch))):
                erros.append('letra sem glifo: %r' % ch)
        except Exception:
            erros.append('letra sem glifo: %r' % ch)
    if not jp.endswith('<w>'):
        # fala que fecha sozinha: precisa aparecer no mesmo tempo do japonês
        for a, b in zip(jp.split('<p>'), pt.split('<p>')):
            va, vb = visivel_tempo(a), visivel_tempo(b)
            lim = max(int(va * 1.3), va + 4)
            if vb > lim:
                erros.append('página longa demais pro tempo (%d letras, máx. %d): "%s"'
                             % (vb, lim, TAG.sub('', b)))
    try:
        tx.codificar(pt)
    except ValueError as e:
        erros.append(str(e))
    return erros


def main():
    tsv = sys.argv[1]
    rom = bytearray(open(sys.argv[2] if len(sys.argv) > 2 else ROM_PADRAO, 'rb').read())
    pf.aplicar_tudo(rom)
    n = ruins = vazias = 0
    with open(tsv, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            pt = (row.get('portugues') or '').strip(' \t\r\n')
            if not pt:
                vazias += 1
                continue
            n += 1
            e = validar(rom, row['japones'], pt)
            if e:
                ruins += 1
                for x in e:
                    print('%s: %s' % (row['id'], x))
    print('--- %d traduzidas, %d com erro, %d vazias' % (n, ruins, vazias))
    sys.exit(1 if ruins else 0)


if __name__ == '__main__':
    main()
