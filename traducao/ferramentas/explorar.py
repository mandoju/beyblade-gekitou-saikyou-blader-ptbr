#!/usr/bin/env python3
"""Explorador automático de telas (sem janela), usando emu.py.

Uso (de dentro de traducao/):
  python3 ferramentas/explorar.py ROM.gba SAVE.sav [rota ...]

Cada rota é uma lista de passos 'BOTAO' ou 'BOTAO*n' ou 'espera:N'. A partir do
estado "menu principal" (salvo uma vez), executa a rota e grava um PNG por passo em
screens/auto/<rota>_<k>.png. Acusa TELA BRANCA (>90% branco) ou PRETA travada.
Gera também screens/auto/<rota>_folha.png com todos os passos lado a lado.
"""
import os
import sys
import shutil
import tempfile
import importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('emu', os.path.join(AQUI, 'emu.py'))
emu = importlib.util.module_from_spec(_s)
_s.loader.exec_module(emu)
CORE = os.path.join(AQUI, 'core', 'mgba_libretro.dylib')

# Do boot até o menu principal (com save existente: Start -> Continuar).
ATE_MENU = [('START', 90), ('A', 120), ('A', 150)]

ROTAS = {
    # menu principal: DIREITA anda: 0 Bey Battle, 1 Custom, 2 Shooter, 3 Catálogo,
    # 4 Conexão, 5 Status
    'menu': ['espera:30'] + ['RIGHT'] * 6,
    # rotas que começam no boot (antes de apertar Start)
    'boot:titulo': ['espera:60', 'START', 'espera:30', 'RIGHT', 'LEFT', 'B'],
    'battle': ['A', 'A', 'A', 'A', 'A', 'A', 'A', 'A', 'A', 'A', 'A', 'A'],
    'custom': ['RIGHT', 'A', 'espera:60', 'A', 'DOWN', 'A', 'RIGHT', 'A', 'B', 'DOWN', 'A', 'B', 'B'],
    'shooter': ['RIGHT*2', 'A', 'espera:60', 'RIGHT', 'RIGHT', 'A', 'A', 'B'],
    'catalogo': ['RIGHT*3', 'A', 'espera:60', 'RIGHT', 'DOWN', 'A', 'A', 'DOWN', 'A', 'B', 'B'],
    'conexao': ['RIGHT*4', 'A', 'espera:60', 'A', 'DOWN', 'A', 'B', 'B'],
    'status': ['RIGHT*5', 'A', 'espera:60', 'RIGHT', 'RIGHT', 'DOWN', 'A', 'A', 'B', 'B'],
    'status_bey': ['RIGHT*5', 'A', 'espera:60', 'A', 'espera:120', 'RIGHT', 'espera:60', 'A', 'espera:60'],
    'personagem': ['RIGHT*5', 'A', 'espera:60', 'RIGHT', 'A', 'espera:90', 'RIGHT', 'RIGHT', 'DOWN', 'A', 'B'],
    'luta_longa': ['A*11', 'espera:120'] + ['A*8', 'espera:120'] * 40,
    'boot:novo': ['espera:60', 'START', 'espera:60', 'A', 'espera:60', 'RIGHT', 'espera:20', 'A',
                  'espera:60', 'LEFT', 'A', 'espera:90'] + ['A', 'espera:40'] * 24,
    # seleção de personagem do jogo novo: passa por todos (nome e Bit trocam no mesmo lugar)
    'boot:selecao': ['espera:60', 'START', 'espera:60', 'A', 'espera:60', 'RIGHT', 'espera:20', 'A',
                     'espera:60', 'LEFT', 'A', 'espera:90'] + ['RIGHT', 'espera:30', 'LEFT', 'espera:30'] * 3,
    'luta': ['A*11', 'espera:120'] + ['A*3', 'espera:60'] * 22,
}


def boot_menu(e, sav):
    """Liga o jogo e devolve o estado do boot; deixa o emulador no menu principal."""
    e.carregar_sram(open(sav, 'rb').read())
    e.rodar(300)
    boot = e.salvar_estado()
    for b, d in ATE_MENU:
        e.apertar(b, 6, d)
    return boot


def executar(e, passos, prefixo, pasta):
    fotos = []
    for k, p in enumerate(passos):
        if p.startswith('espera:'):
            e.rodar(int(p.split(':')[1]))
        else:
            b, _, n = p.partition('*')
            for _ in range(int(n or 1)):
                e.apertar(b, 6, 40)
        caminho = os.path.join(pasta, '%s_%02d.png' % (prefixo, k))
        e.salvar_png(caminho)
        fotos.append((p, caminho, e.fracao_branca()))
    return fotos


def folha(fotos, saida, colunas=4):
    from PIL import Image, ImageDraw
    n = len(fotos)
    linhas = (n + colunas - 1) // colunas
    W, H = 240, 160
    s = Image.new('RGB', (colunas * (W + 4), linhas * (H + 16)), 'white')
    d = ImageDraw.Draw(s)
    for k, (p, c, f) in enumerate(fotos):
        x, y = (k % colunas) * (W + 4), (k // colunas) * (H + 16)
        s.paste(Image.open(c), (x, y + 14))
        d.text((x + 2, y + 1), '%d %s%s' % (k, p, '  BRANCA' if f > 0.9 else ''), fill='red' if f > 0.9 else 'black')
    s.save(saida)


def main():
    rom, sav = sys.argv[1], sys.argv[2]
    nomes = sys.argv[3:] or list(ROTAS)
    pasta = os.path.join('screens', 'auto')
    os.makedirs(pasta, exist_ok=True)
    tmp = tempfile.mkdtemp()
    r = os.path.join(tmp, 'rom.gba')
    shutil.copy(rom, r)
    e = emu.Emu(CORE, r, tmp)
    boot = boot_menu(e, sav)
    estado = e.salvar_estado()
    for nome in nomes:
        passos = ROTAS[nome] if nome in ROTAS else nome.split(',')
        rotulo = (nome if nome in ROTAS else 'rota').replace(':', '_')
        e.carregar_estado(boot if nome.startswith('boot:') else estado)
        fotos = executar(e, passos, rotulo, pasta)
        folha(fotos, os.path.join(pasta, '%s_folha.png' % rotulo))
        brancas = [k for k, (_, _, f) in enumerate(fotos) if f > 0.9]
        print('%-10s %d passos  %s' % (rotulo, len(fotos), 'BRANCA em %s' % brancas if brancas else 'ok'))
    e.fechar()
    shutil.rmtree(tmp)


if __name__ == '__main__':
    main()
