import sys,os,shutil,tempfile,importlib.util,struct
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
s=importlib.util.spec_from_file_location('g','ferramentas/graficos.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
orig=open('../0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba','rb').read()
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
ex.executar(e,['RIGHT*5','A','espera:60','A','espera:90'],'rot','screens/auto')
vram=e.ler(0x06000000,0x10000); mapa=vram[2*0x800:3*0x800]
row=[struct.unpack_from('<H',mapa,(4*32+x)*2)[0] for x in range(19,24)]
print('entradas y4:',[hex(v) for v in row])
seq=struct.pack('<4H',*row[:4])
i=orig.find(seq); print('na ROM bruta:',hex(i) if i>=0 else None)
# search decompressed resources
for k in range(g.QTD0):
    try: rr=g.recurso(orig,k)
    except Exception: continue
    if rr and seq in rr: print('recurso',k,rr[:4],'off',hex(rr.find(seq)),'dims',rr[4:8].hex())
# also search with tile indices only (no palette) as u16 little and as bytes
t=[v&0x3ff for v in row[:4]]; print('tiles',t)
for k in range(g.QTD0):
    try: rr=g.recurso(orig,k)
    except Exception: continue
    if rr and rr[:3]==b'SCR' and struct.pack('<4H',*t) in rr: print('SCR sem paleta',k)
