import sys,os,shutil,tempfile,importlib.util,struct
from PIL import Image
s=importlib.util.spec_from_file_location('ex','ferramentas/explorar.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
s=importlib.util.spec_from_file_location('g','ferramentas/graficos.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
orig=open('../0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba','rb').read()
img=g.recurso(orig,1727)[8:]
SZ={(0,0):(1,1),(0,1):(2,2),(0,2):(4,4),(0,3):(8,8),(1,0):(2,1),(1,1):(4,1),(1,2):(4,2),(1,3):(8,4),(2,0):(1,2),(2,1):(1,4),(2,2):(2,4),(2,3):(4,8)}
tmp=tempfile.mkdtemp(); r=os.path.join(tmp,'rom.gba'); shutil.copy(sys.argv[1],r)
e=ex.emu.Emu(ex.CORE,r,tmp); ex.boot_menu(e,'Beyblade_PT_v7.sav')
ex.executar(e,ex.ROTAS['luta_longa'][:21],'q','screens/auto')
oam=e.ler(0x07000000,0x400); vram=e.ler(0x06010000,0x8000); pal=e.ler(0x05000200,0x200)
base=vram.find(img[:32*4]); print('1727 em OBJ tile',base/32)
P=lambda b: [((c&31)*8,(c>>5&31)*8,(c>>10&31)*8) for c in struct.unpack_from('<16H',pal,b*32)]
for i in range(128):
    a0,a1,a2=struct.unpack_from('<HHH',oam,i*8)
    if not (a0>>8)&1: continue
    w,h=SZ[(a0>>14,a1>>14)]; tile=a2&1023; rel=tile-base//32
    print('sprite',i,'pos',(a1&511,a0&255),'tam',(w,h),'tiles do 1727: %d..%d'%(rel,rel+w*h-1),'pal',a2>>12)
    im=Image.new('RGB',(w*8,h*8)); pp=P(a2>>12)
    for k in range(w*h):
        t=vram[(tile+k)*32:(tile+k)*32+32]
        for y in range(8):
            for x in range(8):
                b=t[y*4+x//2]; c=(b>>4) if x&1 else b&15
                im.putpixel(((k%w)*8+x,(k//w)*8+y),pp[c] if c else (40,90,40))
    im.resize((w*32,h*32),Image.NEAREST).save('graficos/carimbo_spr%d.png'%i)
