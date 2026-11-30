# Guia de tradução de ROMs de GBA (japonês → português)

Tudo o que aprendemos traduzindo *Bakuten Shoot Beyblade – Gekitou! Saikyou Blader*, escrito para
reaproveitar em outras ROMs. As notas específicas do Beyblade (offsets, formatos) estão em
[`NOTAS_BEYBLADE.md`](NOTAS_BEYBLADE.md). As ferramentas estão em
[`../traducao/ferramentas/`](../traducao/ferramentas/README.md).

---

## 0. Preparar o ambiente (uma vez)

```bash
python3 -m venv ~/rom-venv
~/rom-venv/bin/pip install capstone pillow
```

- **capstone**: disassembler ARM/Thumb (ler o código do jogo).
- **pillow**: gerar PNGs (fontes, gráficos, folhas de prints).
- **mGBA** (app) para jogar e rodar scripts Lua (Tools → Scripting).
- **Núcleo libretro do mGBA** (`mgba_libretro.dylib`, do buildbot do libretro) para testes
  automáticos sem janela com `emu.py`. Já está em `traducao/ferramentas/core/`.

Regra de ouro: **nunca altere a ROM original**. Todas as ferramentas leem a original e geram uma
ROM nova.

---

## 1. Ordem de trabalho que funcionou

1. **Achar o texto.** Varrer a ROM procurando Shift-JIS (kana/kanji em sequência). Ver os códigos
   de controle em volta (quebra de linha, página, fim, espera).
2. **Achar a rotina que desenha texto** e a(s) **fonte(s)**. Descobrir se existe modo de meia
   largura (8 px) e se a fonte tem letras latinas.
3. **Resolver a fonte**: ativar meia largura e desenhar acentos em glifos vazios. Testar no jogo.
4. **Resolver o espaço**: descobrir como o texto é referenciado (ponteiros, tabela de pacote,
   índice) para poder gravar texto maior no espaço livre do fim da ROM.
5. **Extrair tudo para TSV**, com tags legíveis, e testar ida e volta (decodificar → codificar dá
   os mesmos bytes).
6. **Traduzir** (glossário primeiro; lotes em paralelo; validador automático).
7. **Textos de sistema** (menus, nomes, itens) — normalmente strings com ponteiro absoluto.
8. **Gráficos com texto** (títulos, botões, carimbos) — descomprimir, redesenhar, recomprimir.
9. **Testar tudo automaticamente** (emulador sem janela, rotas de botões, folhas de prints) e
   corrigir o que aparecer.

---

## 2. Achar texto e códigos de controle

- Shift-JIS: byte 1 em `0x81–0x9F` ou `0xE0–0xEF`, byte 2 em `0x40–0xFC`. Uma regex simples
  acha sequências; filtre as que têm kana/kanji.
- Olhe os bytes **entre** as falas: códigos de controle costumam ser ASCII duplicado (no Beyblade:
  `KK` linha, `PP` página, `WW` espera botão, `EE` fim, `FF n 0` retrato, `WF n 0` pausa,
  `N1`/`N2` nome).
- **Atenção a parâmetros escondidos**: no Beyblade o `EE` lia os 2 bytes seguintes como tempo de
  exibição. Ao regravar, copie esses bytes do original.
- Para achar a rotina que interpreta o texto: procure no código Thumb `cmp rX, #imm` com os
  códigos de controle próximos (ex.: `#0x4B`, `#0x45`, `#0x50`). Se não achar, o interpretador
  pode usar **tabela de saltos** (`subs r0,#0x45; cmp r0,#0x12; bhi; ldr pc,...`).
- Strings com códigos que o Python não decodifica (ícones especiais do jogo) **não podem ser
  descartadas**: represente como `<sj:XXXX>` e preserve.

---

## 3. Fonte e acentos

- Procure a rotina que desenha cada caractere e as tabelas/recursos de fonte (1bpp é comum).
- Muitos jogos têm **duas fontes**: larga (16 px por caractere) e meia largura (8 px). Ativar a
  meia largura dobra o número de letras por linha. No Beyblade bastou trocar **um desvio** na
  função comum de desenho (`bne` → `b`) para tudo usar meia largura.
- **Acentos**: desenhe á à â ã é ê í ó ô õ ú ç (e maiúsculas) em **glifos vazios** da fonte e
  mapeie esses códigos no codificador. Maiúsculas acentuadas: tire uma linha repetida da letra
  para abrir espaço ao acento.
- **Espaço**: se o jogo usa o espaço largo (`　`) para *limpar* caixas desenhando espaços, não o
  transforme em 8 px — use outro código de glifo vazio para o espaço do português e mantenha o
  `　` largo no modo original (no Beyblade: gancho em `0x0800AC44`).
- **Pontuação japonesa**: reticências (`…`) e outros sinais ficam no meio da altura na fonte
  japonesa. Redesenhe na base da linha para o português.
- **Buffers na pilha**: interpretadores costumam montar a linha num buffer pequeno do tamanho do
  japonês. Linhas maiores estouram a pilha. Aumente o `sub sp/add sp` da função.

---

## 4. Espaço para texto maior (realocação)

- Descubra **como** o texto é achado:
  - ponteiros absolutos (`0x08xxxxxx`) em tabelas ou nos pools de constantes do código;
  - **pacotes de recursos** (tabela de offsets relativos a uma base) — o caso das falas do
    Beyblade: cada fala é um arquivo do pacote;
  - índices em scripts (mais difícil).
- O fim da ROM costuma ter MBs livres (`0x00`/`0xFF`). Grave lá alinhado em 4 e troque o ponteiro
  ou o offset. Nunca mexa no script.
- Varra a ROM inteira por u32 que apontam para o começo de cada string. Use **também** cada
  endereço apontado como candidato a início de string (a varredura sequencial pode começar no
  meio de dados e pular strings).
- Strings **sem** ponteiro: só dá para gravar no lugar (mesmo tamanho em bytes).
- **Não traduza** tabelas de conversão (ex.: tabela de ゛/゜ de kana) nem strings de menus de
  debug — elas parecem texto mas são dados.

---

## 5. LIMITES DE TAMANHO — a lição mais cara

O texto traduzido "cabe" no arquivo, mas a **tela** tem limites que não aparecem no código.
Passar deles pode só cortar o texto **ou travar o jogo**. Regras que valeram:

| Tipo de texto | Limite seguro |
|---|---|
| Caixa de diálogo | medir na tela (Beyblade: 22 letras/linha, 2 linhas/página) |
| Janelas de menu com área fixa de tiles | **nº de letras do japonês** (cada kana = 1 tile no modo meia largura) — passar disso travou a tela (tela branca) |
| Rótulo seguido de número desenhado em posição fixa | exatamente o nº de letras do japonês |
| Menu de comandos de batalha | medir (Beyblade: 10) |
| Falas que **fecham sozinhas** (sem esperar botão) | ≤ max(JP × 1,3, JP + 4) por página — senão somem antes de terminar de aparecer |
| Nomes **copiados para o save** (nome padrão do personagem/item) | **o campo do save** (Beyblade: 8 letras). Passar disso corrompe o save e trava telas depois |
| Mensagens de link (modo largo) | o dobro, pois o `　` ocupa 2 tiles |

Outras armadilhas:
- Se o japonês **termina com `　`**, ele estava apagando o texto anterior: complete o português
  com espaços até o mesmo tamanho.
- Ao centralizar, centralize dentro do limite real, não da largura da janela.
- `str.strip()` do Python **remove o `　`**: use `strip(' \t\r\n')`.
- Tiles **compartilhados**: dois botões podem usar os mesmos tiles de um atlas (ex.: o "かん" de
  "ずかん" reaproveitado em "こうかん"). Escolha textos que funcionem nos dois ou deixe a parte
  compartilhada vazia.

---

## 6. Gráficos com texto

1. **Achar o recurso**: com o jogo na tela, salve a VRAM (Lua `vram_telas.lua` ou `emu.py`) e
   compare os tiles com todos os recursos de imagem descomprimidos (`quais.py`).
2. **Descomprimir**: identificar o formato (cabeçalho mágico + descompressor no código). No
   Beyblade era LZSS com janela de 1 KB ("ECD"); o compressor reescrito gera dados compatíveis.
3. **Entender a montagem**:
   - BG: o mapa (SCR) diz qual tile vai em cada célula. Rótulos montados por tile podem ser
     trocados **reescrevendo o mapa** para tiles novos (inclusive tabelas sem compressão).
     **Cuidado:** não procure as sequências de tiles em todos os mapas — imagens comuns têm
     tiles consecutivos que batem por acaso. Só altere mapas que contêm o conjunto completo de
     rótulos (ou uma lista conferida), e compare a VRAM com a ROM original depois.
   - Sprites: leia a OAM (posição, tamanho, tile inicial). Veja se o mapeamento é **1D ou 2D**
     (bit 6 do DISPCNT). Sprites afins (escalados) aparecem com bit 8 do atributo 0.
4. **Redesenhar** no mesmo estilo:
   - texto simples 1 cor → use os **glifos da própria fonte** do jogo;
   - letras grossas com contorno/degradê → fonte TTF do sistema sem antialias + contorno +
     degradê com os **mesmos índices de paleta** (`fonte_grossa.py`);
   - textos minúsculos (8 px) → fonte 3×5 própria (`fonte_mini.py`).
5. **Recomprimir, gravar no espaço livre e trocar o offset** do recurso na tabela do pacote.
6. Palavras inglesas em katakana viram **inglês** (Shooter, Character, Status, Stage…). Logo do
   jogo: manter.

---

## 7. Testes automáticos (o que mais economizou tempo)

- `emu.py` roda o núcleo libretro do mGBA via ctypes, sem janela: aperta botões, tira prints,
  lê/escreve memória (via `SET_MEMORY_MAPS`, que vem com a flag experimental `0x10000`), salva e
  carrega estado.
- `explorar.py`: rotas de botões a partir do menu ou do boot; gera folhas de prints por rota e
  marca telas brancas (lembre: muitas são só fades).
- `cacar_culpado.py`: **busca binária** liga as traduções aos poucos e acha exatamente quais
  strings travam uma tela. Pode haver **mais de um culpado** — por isso ele reverte e repete.
- `jogar.py`: jogador automático (trava a vida/rotação do jogador na RAM, aperta A, reconhece a
  tela de seleção) que avança pela história e registra quais imagens passam pela VRAM.
- Para pular fases: diffe o save, ache o byte de fase/progresso e recalcule o **checksum**
  (Beyblade: soma de bytes).
- Antes de culpar a tradução, rode o mesmo teste na **ROM original**.

---

## 8. Tradução em massa

- Monte primeiro um **glossário** (nomes oficiais da dublagem BR, golpes, termos) e o tom.
- Divida o TSV em lotes de tamanho de texto parecido e traduza em paralelo, cada lote com o
  **validador** obrigatório (tags iguais, mesmo final, limite por linha, letras com glifo,
  regra de tempo).
- Depois, padronize termos divergentes entre lotes e mantenha os lotes como fonte da verdade
  (`juntar_lotes.py` copia para o TSV principal).

---

## 9. Checklist para uma ROM nova

- [ ] Backup da ROM original; SHA-1 anotado.
- [ ] Achar texto, códigos de controle e parâmetros escondidos.
- [ ] Achar fonte(s), rotina de desenho, modo meia largura; desenhar acentos; testar.
- [ ] Achar buffers de linha na pilha; aumentar.
- [ ] Achar como o texto é referenciado; realocar; testar ida e volta.
- [ ] Extrair falas e sistema para TSV; glossário; traduzir; validar.
- [ ] Medir limites reais de cada tipo de tela; regras no validador.
- [ ] Nomes padrão copiados para o save ≤ campo do save.
- [ ] Gráficos com texto: achar via VRAM, descomprimir, redesenhar, recomprimir.
- [ ] Testes automáticos de todas as telas e fases; comparar com a ROM original.
