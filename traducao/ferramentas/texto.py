#!/usr/bin/env python3
"""Extrai e reinsere as falas do Beyblade Gekitou! Saikyou Blade (GBA).

Cada fala é um ARQUIVO dentro dos pacotes de recursos (tabela em 0x08120AC8):
  pacote 1 em 0x31CD4C, pacote 2 em 0x32AACC. Cada pacote começa com uma tabela
  de deslocamentos u32 (relativos ao início do pacote). Para realocar uma fala,
  a gente grava o texto novo no espaço livre do fim da ROM e troca o deslocamento.

Uso:
  python3 texto.py extrair ROM_ORIGINAL.gba script.tsv
  python3 texto.py montar  ROM_ORIGINAL.gba script.tsv SAIDA.gba [--sistema sistema.tsv]
  python3 texto.py teste   ROM_ORIGINAL.gba SAIDA.gba     (fala de teste em tudo)

Tags no texto:
  <n> nova linha   <p> nova página   <w> espera botão
  <rosto:N> troca o retrato/expressão (FF N 00)
  <espera:N> pausa de N quadros (WF N 00)
  <N1> <N2> nomes inseridos pelo jogo
"""
import csv
import os
import re
import struct
import sys
import importlib.util

PACOTES = {1: 0x31CD4C, 2: 0x32AACC}
QTD_ENTRADAS = {1: 620, 2: 848}   # fixo: numa ROM montada a 1ª entrada muda
INICIO_LIVRE = 0x340000          # a ROM original termina em 0x339110
LIMITE_LINHA = 22                # letras por linha na caixa de diálogo

_spec = importlib.util.spec_from_file_location(
    'patch_fonte', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_fonte.py'))
pf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pf)


def u32(rom, a):
    return struct.unpack_from('<I', rom, a)[0]


def arquivos_de_texto(rom):
    """Gera (pacote, índice, endereço) de cada arquivo que é fala."""
    for n, base in PACOTES.items():
        qtd = QTD_ENTRADAS[n]
        for i in range(qtd):
            off = u32(rom, base + 4 * i)
            if not off:
                continue
            a = base + off
            c = rom[a]
            if 0x81 <= c <= 0x9F or 0xE0 <= c <= 0xEF or \
                    rom[a:a + 2] in (b'FF', b'WF', b'KK', b'PP', b'WW', b'EE'):
                yield n, i, a


def decodificar(rom, a):
    """Bytes do jogo -> texto com tags. Para no primeiro EE."""
    s, p = '', a
    while True:
        c = rom[p]
        if 0x81 <= c <= 0x9F or 0xE0 <= c <= 0xEF:
            try:
                s += rom[p:p + 2].decode('shift_jis')
            except UnicodeDecodeError:
                s += '<sj:%02x%02x>' % (c, rom[p + 1])
            p += 2
            continue
        dois = bytes(rom[p:p + 2])
        if dois == b'EE':
            return s
        if dois in (b'FF', b'WF'):
            nome = 'rosto' if dois == b'FF' else 'espera'
            if rom[p + 3] == 0:
                s += '<%s:%d>' % (nome, rom[p + 2])
            else:
                s += '<%s_hex:%02x%02x>' % (nome, rom[p + 2], rom[p + 3])
            p += 4
            continue
        if dois in (b'KK', b'PP', b'WW'):
            s += {b'KK': '<n>', b'PP': '<p>', b'WW': '<w>'}[dois]
            p += 2
            continue
        if dois[0:1] == b'N' and 0x30 <= dois[1] <= 0x39:
            s += '<%s>' % dois.decode()
            p += 2
            continue
        raise ValueError('código desconhecido em %s: %s' % (hex(p), rom[p:p + 6].hex()))


TAG = re.compile(r'<([^>]+)>')


def codificar(texto):
    """Texto com tags -> bytes do jogo, terminando em EE."""
    out = bytearray()
    pos = 0
    for m in TAG.finditer(texto + '<fim>'):
        for ch in texto[pos:m.start()]:
            try:
                c = pf.char_code(ch)
            except UnicodeEncodeError:
                raise ValueError('letra sem glifo: %r' % ch)
            out += bytes([c >> 8, c & 0xFF])
        pos = m.end()
        t = m.group(1)
        if t == 'fim':
            break
        if t in ('n', 'p', 'w'):
            out += {'n': b'KK', 'p': b'PP', 'w': b'WW'}[t]
        elif t in ('N1', 'N2', 'N3'):
            out += t.encode()
        elif t.startswith('rosto:'):
            out += b'FF' + bytes([int(t[6:]), 0])
        elif t.startswith('espera:'):
            out += b'WF' + bytes([int(t[7:]), 0])
        elif t.startswith(('rosto_hex:', 'espera_hex:')):
            out += (b'FF' if t.startswith('rosto') else b'WF') + bytes.fromhex(t.split(':')[1])
        elif t.startswith('sj:'):
            out += bytes.fromhex(t[3:])
        else:
            raise ValueError('tag desconhecida: <%s>' % t)
    return bytes(out) + b'EE'


def linhas_longas(texto):
    """Lista as linhas que passam do limite (nomes <N1> contam como 8 letras)."""
    ruins = []
    for linha in re.split(r'<n>|<p>', texto):
        visivel = re.sub(r'<N\d>', 'X' * 8, linha)
        visivel = TAG.sub('', visivel)
        if len(visivel) > LIMITE_LINHA:
            ruins.append(visivel)
    return ruins


def extrair(rom, saida):
    with open(saida, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['id', 'japones', 'portugues', 'notas'])
        n = 0
        for pac, i, a in arquivos_de_texto(rom):
            w.writerow(['%d:%d' % (pac, i), decodificar(rom, a), '', ''])
            n += 1
    print('%d falas extraídas para %s' % (n, saida))


class Montador:
    def __init__(self, rom):
        self.rom = rom
        self.livre = INICIO_LIVRE
        assert not any(rom[INICIO_LIVRE:INICIO_LIVRE + 0x1000].strip(b'\xff\x00'))

    def gravar(self, pac, idx, dados):
        base = PACOTES[pac]
        a = (self.livre + 3) & ~3
        if a + len(dados) > len(self.rom):
            raise RuntimeError('acabou o espaço livre da ROM')
        self.rom[a:a + len(dados)] = dados
        struct.pack_into('<I', self.rom, base + 4 * idx, a - base)
        self.livre = a + len(dados)

    def gravar_bruto(self, dados):
        """Grava no espaço livre (alinhado a 4) e devolve o endereço."""
        a = (self.livre + 3) & ~3
        if a + len(dados) > len(self.rom):
            raise RuntimeError('acabou o espaço livre da ROM')
        self.rom[a:a + len(dados)] = dados
        self.livre = a + len(dados)
        return a


def fim_da_fala(rom, a):
    """Endereço do código EE que encerra a fala que começa em a."""
    p = a
    while True:
        c = rom[p]
        if 0x81 <= c <= 0x9F or 0xE0 <= c <= 0xEF:
            p += 2
            continue
        dois = bytes(rom[p:p + 2])
        if dois == b'EE':
            return p
        p += 4 if dois in (b'FF', b'WF') else 2


def parametros_originais(rom):
    """O interpretador lê os 2 bytes DEPOIS do EE como tempo de exibição
    (0 = até o jogo fechar). Guarda os originais para regravar junto."""
    return {(p, i): bytes(rom[fim_da_fala(rom, a) + 2:fim_da_fala(rom, a) + 4])
            for p, i, a in arquivos_de_texto(rom)}


def montar(rom, tsv, sistema_tsv=None):
    original = bytes(rom)
    param = parametros_originais(rom)
    pf.aplicar_tudo(rom)
    m = Montador(rom)
    erros, n = [], 0
    with open(tsv, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            pt = (row.get('portugues') or '').strip(' \t\r\n')
            if not pt:
                continue
            pac, idx = map(int, row['id'].split(':'))
            for l in linhas_longas(pt):
                erros.append('%s: linha com %d letras: %s' % (row['id'], len(l), l))
            try:
                m.gravar(pac, idx, codificar(pt) + param[(pac, idx)])
                n += 1
            except ValueError as e:
                erros.append('%s: %s' % (row['id'], e))
    for e in erros:
        print('AVISO', e)
    print('%d falas inseridas; espaço usado até %s' % (n, hex(m.livre)))
    if sistema_tsv:
        _s2 = importlib.util.spec_from_file_location(
            'sistema', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sistema.py'))
        sis = importlib.util.module_from_spec(_s2)
        _s2.loader.exec_module(sis)
        sis.aplicar(rom, original, sistema_tsv, m, pf.char_code)
        print('espaço usado até %s' % hex(m.livre))
    _s3 = importlib.util.spec_from_file_location(
        'titulos', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'titulos.py'))
    tit = importlib.util.module_from_spec(_s3)
    _s3.loader.exec_module(tit)
    tit.aplicar(rom, original, m, pf)
    print('espaço usado até %s' % hex(m.livre))


def teste(rom):
    """Coloca uma fala longa em TODOS os arquivos, mostrando o id de cada um."""
    pf.aplicar_tudo(rom)
    m = Montador(rom)
    for pac, i, a in list(arquivos_de_texto(rom)):
        orig = decodificar(rom, a)
        rosto = re.match(r'<rosto:\d+>', orig)
        txt = (rosto.group(0) if rosto else '') + \
            'Fala %d:%d realocada!<n>Bem maior que a original.<p>' \
            'Segunda página: ação,<n>coração e emoção. Ok!<w>' % (pac, i)
        m.gravar(pac, i, codificar(txt))
    print('teste: falas regravadas; espaço usado até %s' % hex(m.livre))


def diagnostico(rom):
    """Páginas de tamanhos bem diferentes, para ver se sobra lixo na troca."""
    pf.aplicar_tudo(rom)
    m = Montador(rom)
    for pac, i, a in list(arquivos_de_texto(rom)):
        orig = decodificar(rom, a)
        rosto = re.match(r'<rosto:\d+>', orig)
        txt = (rosto.group(0) if rosto else '') + \
            'Pag1 %d:%d 89012345678XY<n>ABCDEFGHIJKLMNOPQRSTUV<p>' \
            'Pag2 curta<n>ok<p>' \
            'Pag3 só uma linha<w>' % (pac, i)
        m.gravar(pac, i, codificar(txt))
    print('diagnóstico gravado; espaço usado até %s' % hex(m.livre))


def main():
    cmd = sys.argv[1]
    rom = bytearray(open(sys.argv[2], 'rb').read())
    if cmd == 'extrair':
        extrair(rom, sys.argv[3])
        return
    if cmd == 'montar':
        sis = sys.argv[sys.argv.index('--sistema') + 1] if '--sistema' in sys.argv else None
        montar(rom, sys.argv[3], sis)
        saida = sys.argv[4]
    elif cmd == 'teste':
        teste(rom)
        saida = sys.argv[3]
    elif cmd == 'diagnostico':
        diagnostico(rom)
        saida = sys.argv[3]
    else:
        sys.exit(__doc__)
    open(saida, 'wb').write(rom)
    print('ROM gerada:', saida)


if __name__ == '__main__':
    main()
