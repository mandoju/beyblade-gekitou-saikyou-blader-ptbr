import sys,os,shutil,tempfile,importlib.util,struct
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
s=importlib.util.spec_from_file_location('g','ferramentas/graficos.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
rom=sys.argv[1]; orig=open('../0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba','rb').read()
atl=g.recurso(orig,1868)[8:]; W=32
idx={}
for k in range(len(atl)//32):
    t=atl[k*32:k*32+32]
    if any(t): idx.setdefault(t,(k%W,k//W))
SZ={(0,0):(1,1),(0,1):(2,2),(0,2):(4,4),(0,3):(8,8),(1,0):(2,1),(1,1):(4,1),(1,2):(4,2),(1,3):(8,4),(2,0):(1,2),(2,1):(1,4),(2,2):(2,4),(2,3):(4,8)}
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(rom,r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav'); st=e.salvar_estado()
print('regioes',[hex(a) for a,_,_ in e.regioes])
for nome,rota in [('status',['RIGHT*5','A','espera:60']),('conexao',['RIGHT*4','A','espera:60']),('fase',['A','espera:60'])]:
    e.carregar_estado(st); ex.executar(e,rota,'oam_'+nome,'screens/auto')
    oam=e.ler(0x07000000,0x400); vram=e.ler(0x06010000,0x8000)
    print(nome)
    for i in range(128):
        a0,a1,a2=struct.unpack_from('<HHH',oam,i*8)
        if (a0>>8)&3==2 or (a0&255)>=160: continue
        w,h=SZ[(a0>>14,a1>>14)]; tile=a2&1023
        print('   pos',(a1&511,a0&255),'tam',(w,h),'atlas',idx.get(vram[tile*32:tile*32+32]))
e.fechar()
