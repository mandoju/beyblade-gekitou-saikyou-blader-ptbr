import sys,os,shutil,tempfile,importlib.util
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
a=open('Beyblade_PT_v7.sav','rb').read()
e.carregar_estado(open('screens/jogo2/final.state','rb').read()); e.rodar(10)
b=e.sram()
d=[(i,a[i],b[i]) for i in range(min(len(a),len(b))) if a[i]!=b[i]]
print(len(d),'bytes diferentes'); print([(hex(i),x,y) for i,x,y in d[:80]])
# EWRAM game-state struct candidates near 0x02000000..: compare too
