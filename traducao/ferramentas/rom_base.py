"""Onde está a ROM japonesa original (que NÃO vai para o repositório).

Ordem de busca:
  1. variável de ambiente BEYBLADE_ROM
  2. rom/beyblade_jp.gba (na raiz do repositório)
  3. o nome original do dump na raiz do repositório
"""
import os
import hashlib

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SHA1_ESPERADO = 'f729e11ea8bb4f71445330ca4bec09bdb51f8eb2'
CANDIDATOS = [
    os.path.join(RAIZ, 'rom', 'beyblade_jp.gba'),
    os.path.join(RAIZ, '0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba'),
]


def caminho():
    if os.environ.get('BEYBLADE_ROM'):
        return os.environ['BEYBLADE_ROM']
    for c in CANDIDATOS:
        if os.path.exists(c):
            return c
    raise FileNotFoundError(
        'ROM japonesa não encontrada. Coloque o seu dump em rom/beyblade_jp.gba '
        'ou defina BEYBLADE_ROM=/caminho/da/rom.gba')


def conferir(dados):
    sha = hashlib.sha1(dados).hexdigest()
    if sha != SHA1_ESPERADO:
        raise SystemExit('SHA-1 da ROM é %s, esperado %s (veja o README: precisa ser o dump '
                         'japonês sem alterações).' % (sha, SHA1_ESPERADO))
