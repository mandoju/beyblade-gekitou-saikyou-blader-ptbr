import sys,os,shutil,tempfile,importlib.util,struct,hashlib
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
rom=sys.argv[1]; base=bytearray(open('Beyblade_PT_v7.sav','rb').read())
def fix(d): struct.pack_into('<H',d,8,sum(d[0x0c:0x400])&0xffff); return d
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(rom,r)
e=ex.emu.Emu(ex.CORE,r,tmp)
def tela(sav):
    e.lib.retro_reset(); e.carregar_sram(bytes(sav)); e.rodar(300)
    for b,dd in ex.ATE_MENU: e.apertar(b,6,dd)
    e.apertar('A',6,60)
    px,w,h=e.tela(); return hashlib.md5(str(px[w*70:w*130]).encode()).hexdigest()
h0=tela(fix(bytearray(base)))
print('base',h0)
cands=[i for i in range(0x10,0x400) if 1<=base[i]<=9]
for i in cands:
    d=bytearray(base); d[i]+=1; h=tela(fix(d))
    if h!=h0:
        print('MUDOU',hex(i),base[i],'->',base[i]+1); e.salvar_png('screens/auto/fase_%x.png'%i)
