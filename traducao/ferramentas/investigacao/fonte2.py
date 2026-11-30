import sys,os,shutil,tempfile,importlib.util,struct
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
s=importlib.util.spec_from_file_location('g','ferramentas/graficos.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
orig=open('../0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba','rb').read()
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
ex.executar(e,['RIGHT*3','A','espera:90'],'f2','screens/auto')
io=e.ler(0x04000000,0x60); vram=e.ler(0x06000000,0x10000)
for bg in range(4):
    cnt=struct.unpack_from('<H',io,8+2*bg)[0]; cb=(cnt>>2)&3
    base=cb*0x4000+128*32; blk=vram[base:base+64*32]
    for k in range(g.QTD0):
        try: rr=g.recurso(orig,k)
        except Exception: continue
        if rr and rr[:3]==b'IMG' and len(rr)-8>=64*32 and rr[8+32*32:8+64*32]==blk[32*32:64*32]:
            print('BG%d cb%d -> fonte recurso %d dims %s'%(bg,cb,k,g.dims(rr)))
