import sys,os,shutil,tempfile,importlib.util
sys.path.insert(0,'ferramentas')
s=importlib.util.spec_from_file_location('emu','ferramentas/emu.py'); emu=importlib.util.module_from_spec(s); s.loader.exec_module(emu)
s=importlib.util.spec_from_file_location('ts','ferramentas/teste_shooter.py'); ts=importlib.util.module_from_spec(s); s.loader.exec_module(ts)
core='ferramentas/core/mgba_libretro.dylib'; sav='Beyblade_PT_v7.sav'
for rom in sys.argv[1:]:
    tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(rom,r)
    e=emu.Emu(core,r,tmp); e.carregar_sram(open(sav,'rb').read()); e.rodar(300)
    if not e.regioes: print('sem mapa de memória'); break
    base=e.ler32(0x03000B24); tam=e.ler32(0x03000A08)
    pico_menu=0
    for b,d in ts.SEQ:
        e.apertar(b,6,d)
    uso=e.ler32(0x030005F0); pico=e.ler32(0x030005E4)
    print('%-28s heap base=%08x tam=%d  uso=%d pico=%d  branca=%.2f'%(os.path.basename(rom),base,tam,uso,pico,e.fracao_branca()))
    e.fechar(); shutil.rmtree(tmp)
