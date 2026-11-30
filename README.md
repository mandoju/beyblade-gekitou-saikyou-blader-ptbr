# Bakuten Shoot Beyblade: Gekitou! Saikyou Blader — Tradução PT-BR

Tradução de fã para **português do Brasil** do jogo de Game Boy Advance
*Bakuten Shoot Beyblade – Gekitou! Saikyou Blader* (爆転シュート ベイブレード 激闘！最強ブレーダー, Takara/Hudson, 2002).

Nomes da dublagem brasileira (Tyson, Kenny, Max, Ray, Kai…), tom informal de anime, e palavras que
o jogo já usava em inglês (Shooter, Status, Stage…) ficam em inglês.

## Status

| Parte | Situação |
|---|---|
| Falas (1.156) | ✅ traduzidas e validadas |
| Menus, nomes, peças, descrições (960 strings) | ✅ traduzidas (5 tabelas internas ficam em japonês de propósito) |
| Fonte com acentos (á ã ç ê…) e meia largura | ✅ |
| Títulos e botões em gráfico | ✅ menu, título, resultado, carimbos, rótulos de atributo, teclado |
| Logo do jogo | mantido original |
| Fases 1 a 5 | ✅ testadas no emulador |
| Final e créditos | ⚠️ traduzidos, ainda não vistos no jogo |

## ROM base

O patch só funciona com este dump (o `build.py` recusa qualquer outro):

| | |
|---|---|
| Código | AHEJ (Japão) |
| Tamanho | 8.388.608 bytes (8 MB) |
| CRC32 | `8A984201` |
| MD5 | `695db30277493070eb57d61c254cd2a6` |
| SHA-1 | `f729e11ea8bb4f71445330ca4bec09bdb51f8eb2` |

**Não peça nem compartilhe ROMs aqui.** Use um dump do seu próprio cartucho.

## Jogar (aplicar o patch)

1. Baixe o `beyblade_ptbr.bps` na página de *Releases*.
2. Aplique na ROM japonesa com o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/)
   (no navegador) ou com o [Flips](https://github.com/Alcaro/Flips).
3. Jogue no mGBA ou em outro emulador de GBA.

## Montar você mesmo

Precisa de Python 3 com `pillow`:

```bash
python3 -m venv .venv
.venv/bin/pip install pillow
cp "/caminho/da/sua/rom.gba" rom/beyblade_jp.gba
.venv/bin/python build.py
```

Sai `build/beyblade_ptbr.gba` e `build/beyblade_ptbr.bps` (o patch é conferido reaplicando-o).
Os títulos em gráfico usam as fontes *Arial Narrow Bold Italic* e *Impact* do macOS; em outro
sistema, defina `FONTES_TTF=/pasta/com/os/ttf`.

Validar os textos (largura das linhas, tags, letras sem glifo, tempo das falas):

```bash
python3 check.py
```

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `traducao/lotes/`, `traducao/lotes_sistema/` | **fonte da verdade** das traduções (TSV) |
| `traducao/script.tsv`, `traducao/sistema.tsv` | tudo junto (gerado pelos lotes) |
| `traducao/glossario.md` | nomes, golpes e termos |
| `traducao/ferramentas/` | extração, montagem, fonte, gráficos, emulador sem janela, testes ([README](traducao/ferramentas/README.md)) |
| `docs/NOTAS_BEYBLADE.md` | offsets, formatos e problemas resolvidos deste jogo |
| `docs/GUIA_TRADUCAO_ROMS_GBA.md` | guia geral para traduzir outras ROMs de GBA |
| `build.py`, `check.py`, `rom.sha1` | montagem, validação, soma da ROM base |

## Testes automáticos

`traducao/ferramentas/emu.py` roda o núcleo libretro do mGBA sem janela. Baixe o
`mgba_libretro` do [buildbot do libretro](https://buildbot.libretro.com/nightly/) para
`traducao/ferramentas/core/`. Depois `explorar.py` percorre os menus e gera folhas de prints, e
`jogar.py` joga a história sozinho.

## Créditos e licença

- Tradução, engenharia reversa e ferramentas feitas com a ajuda de IA (Claude), revisadas e
  testadas no jogo.
- Código e textos da tradução: licença [MIT](LICENSE).
- *Beyblade* e o jogo original pertencem aos seus donos (Takara, Hudson Soft, Aoki Takao e
  parceiros). Tradução não oficial, sem fins lucrativos. Nenhuma ROM é distribuída.
