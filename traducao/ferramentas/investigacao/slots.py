import sys,os,shutil,tempfile,importlib.util,struct
s=importlib.util.spec_from_file_location('emu','ferramentas/emu.py'); emu=importlib.util.module_from_spec(s); s.loader.exec_module(emu)
s=importlib.util.spec_from_file_location('ts','ferramentas/teste_shooter.py'); ts=importlib.util.module_from_spec(s); s.loader.exec_module(ts)
core='ferramentas/core/mgba_libretro.dylib'; sav='Beyblade_PT_v7.sav'
for rom in sys.argv[1:]:
    tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(rom,r)
    e=emu.Emu(core,r,tmp); e.carregar_sram(open(sav,'rb').read()); e.rodar(300)
    for b,d in ts.SEQ[:-1]: e.apertar(b,6,d)
    e.apertar('A',6,0)
    hist=[]
    for q in range(300):
        e.rodar(1)
        t=e.ler(0x03003110,50*0x18)
        ativos=sum(1 for k in range(50) if struct.unpack_from('<I',t,k*0x18+8)[0])
        hist.append(ativos)
    t=e.ler(0x03003110,50*0x18)
    print(os.path.basename(rom),'max slots ativos',max(hist),'final',hist[-1],'branca %.2f'%e.fracao_branca())
    for k in range(50):
        it,cnt,dst,buf,cur,mode=struct.unpack_from('<IIIIIH',t,k*0x18)
        if dst:
            try: txt=e.ler(cur,24)
            except KeyError: txt=b'?'
            print('  slot',k,'dst %08x buf %08x cur %08x modo %d'%(dst,buf,cur,mode),txt.split(b'\0\0')[0].decode('shift_jis','replace'))
    e.fechar(); shutil.rmtree(tmp)
