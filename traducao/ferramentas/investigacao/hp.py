import sys,os,shutil,tempfile,importlib.util,struct
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
ex.executar(e,['A*11','espera:120','A*3','espera:60','A*3','espera:60'],'hp','screens/auto')
def snap(): return e.ler(0x02000000,0x40000)+e.ler(0x03000000,0x8000)
snaps=[snap()]
for k in range(8):
    ex.executar(e,['A*3','espera:60'],'hp','screens/auto'); snaps.append(snap())
e.salvar_png('screens/auto/hp_fim.png')
N=len(snaps[0])//2
cand=[]
for i in range(N):
    vals=[struct.unpack_from('<H',s_,2*i)[0] for s_ in snaps]
    if vals[0]>20 and vals[0]<2000 and all(b<=a for a,b in zip(vals,vals[1:])) and vals[-1]<vals[0] and len(set(vals))>=3:
        a=2*i; end=0x02000000+a if a<0x40000 else 0x03000000+a-0x40000
        cand.append((hex(end),vals))
print(len(cand))
for c in cand[:40]: print(c)
