# Regras do projeto (tradução PT-BR do Beyblade GBA)

- **Nunca** commitar ROMs, saves, estados, prints ou imagens extraídas (veja `.gitignore`).
  A ROM base fica em `rom/beyblade_jp.gba` (SHA-1 em `rom.sha1`).
- Fonte da verdade das traduções: `traducao/lotes/*.tsv` (falas) e `traducao/lotes_sistema/*.tsv`
  (sistema). `script.tsv`/`sistema.tsv` são gerados por `juntar_*.py`.
- Sempre rodar `python3 check.py` depois de mexer em texto, e `build.py` para gerar ROM + patch.
- Estilo: PT-BR informal de anime, nomes da dublagem BR (ver `traducao/glossario.md`); o que já
  está em inglês (katakana de palavra inglesa) fica em inglês. Logo mantido.
- Limites (detalhes em `docs/NOTAS_BEYBLADE.md` e `docs/GUIA_TRADUCAO_ROMS_GBA.md`):
  - diálogo: 22 letras/linha, 2 linhas/página; falas sem `<w>` seguem a regra de tempo;
  - janelas de menu: no máximo o nº de letras do japonês (senão tela branca);
  - descrições de peças (0x4525C–0x46050): 17 letras/linha;
  - nomes copiados para o save: 8 letras.
- Testar tudo no emulador sem janela (`traducao/ferramentas/emu.py`, `explorar.py`, `jogar.py`)
  antes de dizer que está pronto. Antes de culpar a tradução, testar a ROM original.
- Python com pillow/capstone para gráficos e disassembly; `python3 -I` ao rodar ferramentas.
