import sys,os,shutil,tempfile,importlib.util
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
s=importlib.util.spec_from_file_location('g','ferramentas/graficos.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
orig=open('../0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba','rb').read()
res={}
for i in range(g.QTD0):
    try: r=g.recurso(orig,i)
    except Exception: continue
    if r and r[:3]==b'IMG': res[i]=r
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav'); st=e.salvar_estado()
for nome,rota in [('personagem',ex.ROTAS['personagem'][:7]),('luta',['A*11','espera:120','A*3','espera:60','A*3','espera:60'])]:
    e.carregar_estado(st); ex.executar(e,rota,'q_'+nome,'screens/auto')
    vram=e.ler(0x06000000,0x18000); vt={vram[k:k+32] for k in range(0,len(vram),32)}
    out=[]
    for i,rr in res.items():
        tl=[rr[8+k:8+k+32] for k in range(0,len(rr)-8,32)]; nz=[x for x in tl if any(x)]
        if nz:
            m=sum(1 for x in nz if x in vt)
            if m>=max(3,len(nz)*0.5): out.append((i,g.dims(rr)))
    print(nome,out)
