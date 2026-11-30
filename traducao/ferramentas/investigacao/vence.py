import sys,os,shutil,tempfile,importlib.util,struct
from PIL import Image,ImageDraw
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
ex.executar(e,['A*11','espera:120','A*3','espera:60'],'v','screens/auto')
fotos=[]
for q in range(12000):
    v=struct.unpack('<H',e.ler(0x30039c8,2))[0]
    if 0<v<400: e.escrever(0x30039c8,struct.pack('<H',400))
    if q%40==0: e.apertados={8}
    elif q%40==4: e.apertados=set()
    e.rodar(1)
    if q%600==599:
        p='screens/auto/vence_%02d.png'%(q//600); e.salvar_png(p); fotos.append(p)
sh=Image.new('RGB',(244*5,164*4),'white')
for k,p in enumerate(fotos): sh.paste(Image.open(p),((k%5)*244,(k//5)*164))
sh.save('screens/auto/vence_folha.png')
open('screens/apos_vitoria.state','wb').write(e.salvar_estado())
open('screens/apos_vitoria.sav','wb').write(e.sram())
