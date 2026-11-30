# Ferramentas

Rode de dentro de `traducao/` com `python3 -I` (ou `~/rom-venv/bin/python -I` quando precisar de
pillow/capstone). Veja o método em [`../../docs/GUIA_TRADUCAO_ROMS_GBA.md`](../../docs/GUIA_TRADUCAO_ROMS_GBA.md)
e os offsets deste jogo em [`../../docs/NOTAS_BEYBLADE.md`](../../docs/NOTAS_BEYBLADE.md).

**G** = genérico (reaproveita em outra ROM, talvez ajustando constantes) · **B** = específico do Beyblade
(serve de modelo).

## Testes automáticos

| Arquivo | | O que faz |
|---|---|---|
| `emu.py` | G | Roda o núcleo libretro do mGBA sem janela (ctypes): botões, prints, ler/escrever memória, salvar/carregar estado. |
| `core/mgba_libretro.dylib` | G | Núcleo do mGBA (macOS x86_64, buildbot libretro). |
| `explorar.py` | B | Rotas de botões a partir do menu/boot; folhas de prints em `screens/auto/`. Ajuste `ATE_MENU` e `ROTAS`. |
| `jogar.py` | B | Jogador automático (trava rotação do jogador, aperta A, escolhe adversário) e registra imagens vistas. |
| `cacar_culpado.py` | G* | Busca binária das traduções que travam uma tela (depende de um teste como `teste_shooter.py`). |
| `teste_shooter.py` | B | Exemplo de teste: entra numa tela e acusa se ficou branca. |
| `*.lua` | G | Scripts do mGBA (Tools → Scripting): dump de VRAM/OAM por L+R, log de VRAM, heap, screenshot automático. |

## Texto

| Arquivo | | O que faz |
|---|---|---|
| `texto.py` | B | `extrair` falas dos pacotes → TSV com tags; `montar` a ROM (fonte, falas, `--sistema`, gráficos). |
| `validar.py` | G* | Valida o TSV de falas: tags, final, 22 letras/linha, 2 linhas/página, glifos, regra de tempo. |
| `sistema.py` | G* | Strings com ponteiro absoluto: `extrair`, `validar`, aplicar (realoca e troca ponteiros). Suporta `<sj:XXXX>`. |
| `juntar_lotes.py` / `juntar_sistema.py` | G | Copiam traduções dos lotes para o TSV principal. |
| `patch_fonte.py` | B | Acentos em glifos vazios, meia largura, buffers, gancho do `　`, mapa de caracteres. |
| `previa.py` | B | Prévia PNG de uma caixa de diálogo com a fonte patcheada. |

## Gráficos

| Arquivo | | O que faz |
|---|---|---|
| `ecd.py` | B (formato) | Descompressor/compressor LZSS "ECD" (modelo para outros LZSS). |
| `graficos.py` | G* | Ler recursos do pacote, paletas, tiles 4bpp ↔ pixels. |
| `titulos.py` | B | Todas as edições de gráficos (fonte do jogo, fonte grossa, fonte 3×5, atlas, carimbos, rótulos por mapa). |
| `fonte_grossa.py` | G | Texto estilo "grosso com contorno e degradê" a partir de TTF do macOS, nos índices da paleta. |
| `fonte_mini.py` | G | Fonte 3×5 maiúsculas/dígitos para gráficos minúsculos. |

## `investigacao/` (scripts de uma vez, deixados como exemplo)

`dis.py` (disassembler Thumb com literais), `quais.py`/`quais2.py` (quais imagens estão na VRAM),
`oam.py`/`oam_res2.py` (sprites → posição no atlas), `rotulos.py`/`rot2.py` (mapas de BG que usam
uma fonte em tiles), `hp.py`/`forca.py`/`vence.py` (achar e travar vida na RAM), `fase_sav.py`/`difsav.py`
(achar bytes do save), `revisar.py` (folha de imagens novas), `heap_auto.py`/`slots.py` (memória),
`variante.py` (gerar variantes do sistema.tsv). Os caminhos assumem este jogo; adapte antes de usar.
