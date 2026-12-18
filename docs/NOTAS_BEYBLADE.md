# Notas técnicas — Bakuten Shoot Beyblade: Gekitou! Saikyou Blader (GBA, AHEJ)

ROM original: `0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba`
(8 MB, SHA-1 `f729e11ea8bb4f71445330ca4bec09bdb51f8eb2`). A ROM traduzida sai do `build.py` (`build/beyblade_ptbr.gba`). Guia geral: [`GUIA_TRADUCAO_ROMS_GBA.md`](GUIA_TRADUCAO_ROMS_GBA.md).

Endereços: `0x08xxxxxx` = código/ROM na memória; sem `0x08` = offset no arquivo.

## Montar a ROM traduzida

```bash
cp "<sua ROM japonesa>.gba" rom/beyblade_jp.gba
python3 check.py           # junta os lotes e valida
.venv/bin/python build.py  # build/beyblade_ptbr.gba + build/beyblade_ptbr.bps
```
`montar` (chamado pelo build) aplica: fonte e patches de código → falas → textos de sistema → gráficos (`titulos.py`).

## Texto das falas

- Shift-JIS, 2 bytes por letra (o português também: letras de largura cheia, desenhadas com 8 px).
- Códigos: `KK` linha, `PP` página, `WW` espera botão, `EE` fim (+2 bytes de tempo depois!),
  `FF n 00` retrato, `WF n 00` pausa n quadros, `N1`/`N2` nome do jogador; `N1` + `∝` (81E5) acrescenta
  君/ちゃん (removido na tradução).
- Cada fala é um **arquivo** dos pacotes de recursos. Tabela de pacotes em `0x08120AC8`:
  pacote 0 `0x149EDC` (gráficos), pacote 1 `0x31CD4C` (620 entradas), pacote 2 `0x32AACC`
  (848 entradas). Offsets u32 relativos à base do pacote.
- Texto novo vai a partir de `0x340000` (dados originais terminam em `0x339110`).
- Caixa de diálogo: 22 letras/linha, 2 linhas/página. Falas sem `<w>` fecham sozinhas → regra de tempo.
  - Teto duro das falas da história: **25 letras**. `StoryMsg_WriteLine` (0x0800FA98) monta a linha
    num `buf[28]` na pilha (sp+0x0C), 2 bytes por letra + 2 de fim. Com 22 letras (46 bytes) ele passa
    do buffer, mas só por cima das saídas do `Character_GetMsgFaceGfx` (sp+0x28–0x3F), que só valem
    dentro do `<rosto>` — inofensivo enquanto nenhum `<rosto>` vier no meio da linha (hoje: nenhum).
    Com 26+ letras sobrescreve `flag`/`vram` (sp+0x40/0x44) e a fala quebra.

## Fonte e código

| Endereço | O quê |
|---|---|
| `0x14DD2C` | fonte larga 12×12 1bpp (26 bytes/glifo, cabeçalho SJIS de 2 bytes) |
| `0x1B93AC` | fonte meia largura 8×12 1bpp (12 bytes/glifo, 512 glifos) |
| `0x0800AA58` | SJIS → índice do glifo |
| `0x0800ACCC` | cria texto (r2 = modo: 0 largo, 1 meia largura) |
| `0x0800AD68` / `0x0800AD8E` | desenha 1 letra; `bne`→`b` em `0xAD8E` força meia largura global |
| `0x0800AC44` | gancho → `0x0833A000`: `　` (0x8140) continua largo no modo 0 |
| `0x0801E8E6` / `0x0801EB0A` | buffer de linha (pilha) 0x24→0x60 |
| `0x08032774` / `0x08032830` | outro interpretador, buffer 0x24→0x48 |
| acentos | glifos vazios `0x8182–0x818E` (minúsculas) e `0x819A–0x81A5` (maiúsculas); espaço = `0x8151` |
| pontuação | `-`=817C, `'`=8166, `"`=8168, `~`=8160; `…` (8163) e `‥` (8164) redesenhados na base da linha |

## Textos de sistema

- 960 strings, quase todas em `0x41000–0x48000`, por **ponteiro absoluto**; resultado da luta em
  `0x1452AC` ("試合の勝者は" + nome + "君だ！").
- Nomes de peça com ícone de cor usam códigos `81C1–81D9` (o Python não decodifica) → `<sj:XXXX>`.
- `0x4525C–0x46050`: descrições de peças do Catálogo — **máx. 17 letras por linha** (janela).
  `0x45000–0x45240`: créditos (tela própria).
- `0x460C4–0x4614C`: tabela de conversão ゛/゜ — **manter em japonês**.
- `0x46B10–0x46C24`: páginas かな/カナ do teclado de nome (viraram acentos e símbolos).
- `0x41FB4`, `0x41FC8–0x41FF8`: nome padrão da bey e dos boosters **copiados para o save** (≤ 8 letras).
- Tabela de lançadores `0x122328` (0x18 bytes por entrada); nome copiado com limite de 12 por `0x0802E1EC`.
- Personagens: tabela `0x131C14` (nome, nome completo, hiragana).

### Textos completos do port de PC (`traducao/port_completo.tsv`)

Só para o port de PC (decompilação, `PORT_LINGUA=ptbr sh port/compilar_sdl.sh`); a ROM e o
`check.py` não usam este arquivo. Colunas: `id` (o mesmo das `lotes_sistema`), `completo` (o texto
sem abreviar), `copia` (1 = string copiada para a RAM, como os nomes de bey do save: o port acha
pelo conteúdo) e `onde` (anotação). Regras do port: as janelas foram alargadas, mas continuam nos
240x160; golpes até 17 letras (16 na tela Personagem), nome de bey até 2 × 10 letras, instrução do
Custom 17, ajuda do lançador 11, descrição do Catálogo continua com 17 por linha. Não mexer na
coluna `portugues` das lotes por causa do port: a ROM continua com as abreviações.

## Gráficos (pacote 0, compressão "ECD")

- ECD = cabeçalho 16 bytes (`ECD`, flag, n_cru, tam_payload, tam_saída, big-endian) + LZSS
  (janela 1024, início 0x3BE, bit 1 = literal, referência = pos 10 bits + tamanho 6 bits + 3).
  Descompressor do jogo: `0x08004F8C`. Ferramenta: `ecd.py`.
- Tipos: `IMG\0` (modo, larg, alt em tiles; tiles 4bpp), `PLT\0` (n cores + RGB555), `SCR\0` (mapa).

| Recurso | Conteúdo | Tradução |
|---|---|---|
| 1747 | título seleção (プレイヤー/たいせん/しゃ/セレクト, tiles compartilhados) | Jogador / Desafiador |
| 1868 | atlas do menu (sprites; tiles compartilhados entre botões) | Status, Bey Battle, Custom, Shooter, Guia, Conexão… |
| 2751 | tela de título e avisos de save | Start, Continuar, Novo jogo, Sim/Não |
| 2741 | subtítulo 激闘！最強ブレーダー | O Blader Mais Forte! |
| 1792–1856, 1860 | nomes NEXT BATTLE, Player I/II/Enemy | nomes ocidentais |
| 331–345 | nomes do placar (32×8) | fonte 3×5 |
| 1092 / 1098 | etiquetas ENEMY/PLAYER | fonte 3×5 |
| 1527 + SCR 1536/1542 + tabelas `0x144B00–0x145800` | rótulos de atributo (fonte em tiles, base 128) | SLEEP, ATTACK… |
| 2725 | キャラクター・ステータス | Personagem |
| 2688 | abas do teclado | ACENT, SIMB, SPACE, OK |
| 1547 | たいせんけっか | Resultado |
| 1721 / 1727 | carimbo 勝ち/負け (sprites afins 2D, 96×64) | VITÓRIA / DERROTA |
| 1600 / 1640 | グレイト!! / シュート!!ジャスト!! | GREAT!! / SHOOT!! JUST!! |

## RAM, save e testes

- Heap: base `[0x03000B24]`, tamanho `[0x03000A08]` (192 KB); uso `0x030005F0`.
- Slots de texto: `0x03003110` (50 × 0x18).
- Rotação do jogador na batalha: `0x030039C8` (adversário +0x3C).
- Save 32 KB: checksum u16 em `0x08` = soma dos bytes `0x0C–0x3FF`; fase atual `0x332`, fase máxima
  `0x33C` (5 fases); registro da bey em `0x82` (nome 20 bytes + 6 bytes `ff`), stride 0x1C.
- Menu principal com DIREITA: Bey Battle → Custom → Shooter → Guia → Conexão → Status.

## Histórico de problemas resolvidos

| Sintoma | Causa | Correção |
|---|---|---|
| letras largas, 12 por linha | modo largo | meia largura global |
| restos de página anterior | limpeza desenhava `　` em meia largura | gancho `0x0800AC44` |
| estouro de pilha com linha longa | buffer do tamanho do JP | aumentar frame |
| tela Shooter branca | textos de janela maiores que o JP | ≤ nº de letras do JP (achado com `cacar_culpado.py`) |
| falas cortadas na batalha | fecham por tempo | encurtar (regra de tempo) |
| parâmetro do `EE` virou lixo | não copiado | `montar` copia os 2 bytes |
| "ベアリング-BK" em japonês | códigos 81C1+ não decodificáveis | extrair como `<sj:XXXX>` |
| Retângulo de cenário no rosto do Kenny | troca de rótulos aplicada a TODOS os mapas SCR (sequências de tiles iguais por acaso em imagens) | só mapas com os 7 rótulos (1536, 1542) |
| Status > Beyblade trava | nome padrão "Kids Dragoon" estourou campo do save | ≤ 8 letras + reparo do save |
