import sys,os,shutil,tempfile,importlib.util,struct
from PIL import Image,ImageDraw
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
ex.executar(e,['A*11','espera:120','A*3','espera:60'],'f','screens/auto')
st=e.salvar_estado()
cands=[0x30039c8,0x3003a04,0x30039ca,0x3003a06]
fotos=[]
for c in cands:
    e.carregar_estado(st)
    for q in range(4000):
        e.escrever(c,b'\0\0')
        if q%40==0: e.apertados={8}
        elif q%40==4: e.apertados=set()
        e.rodar(1)
    p='screens/auto/forca_%x.png'%c; e.salvar_png(p); fotos.append((c,p))
sh=Image.new('RGB',(244*4,174*3),'white'); d=ImageDraw.Draw(sh)
for k,(c,p) in enumerate(fotos):
    x,y=(k%4)*244,(k//4)*174; sh.paste(Image.open(p),(x,y+12)); d.text((x,y),hex(c),fill='black')
sh.save('screens/auto/forca_folha.png')
