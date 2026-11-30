import sys,os,shutil,tempfile,importlib.util,struct
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
s=importlib.util.spec_from_file_location('g','ferramentas/graficos.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
orig=open('../0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba','rb').read()
font=g.recurso(orig,1527)[8:]; FW,FH=g.dims(g.recurso(orig,1527))
ft={}
for k in range(len(font)//32):
    t=font[k*32:k*32+32]
    if any(t): ft.setdefault(t,k)
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
ex.executar(e,['RIGHT*5','A','espera:60','A','espera:90'],'rot','screens/auto')
io=e.ler(0x04000000,0x60); dispcnt=struct.unpack_from('<H',io,0)[0]
vram=e.ler(0x06000000,0x10000)
print('1527 dims',FW,FH,'dispcnt %04x'%dispcnt)
for bg in range(4):
    cnt=struct.unpack_from('<H',io,8+2*bg)[0]
    cb=(cnt>>2)&3; sb=(cnt>>8)&31; size=cnt>>14
    if not dispcnt&(0x100<<bg): continue
    mapa=vram[sb*0x800:sb*0x800+0x800]
    hits=[]
    for i in range(1024):
        ent=struct.unpack_from('<H',mapa,i*2)[0]; tile=ent&0x3ff
        td=vram[cb*0x4000+tile*32:cb*0x4000+tile*32+32]
        if td in ft: hits.append((i%32,i//32,tile,ft[td]))
    print('BG%d cb%d sb%d'%(bg,cb,sb),'tiles da fonte no mapa:',len(hits))
    linhas={}
    for x,y,t,k in hits: linhas.setdefault(y,[]).append((x,t,k))
    for y in sorted(linhas): print('   y%2d'%y,[(x,'f%d'%k) for x,t,k in sorted(linhas[y])])
