import sys,importlib.util,os,glob
from PIL import Image,ImageDraw
spec=importlib.util.spec_from_file_location('g','ferramentas/graficos.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
rom=open('../0254 - Bakuten Shoot Beyblade - Gekitou! Saikyou Blade (J)(Independent).gba','rb').read()
feitos={1747,1868,2751,2741,1860,2725,1527,2688,1721,1727,1600,1547,1640,1092,1098}|set(range(1792,1860))|set(range(331,346))
revisados=set(int(x) for x in open(sys.argv[2]).read().split()) if os.path.exists(sys.argv[2]) else set()
vis=[int(l.split()[0]) for l in open(sys.argv[1])]
novos=[i for i in vis if i not in feitos and i not in revisados]
ims=[]
for i in novos:
    pal=None
    for k in range(i+1,i+8):
        r=g.recurso(rom,k)
        if r and r[:3]==b'PLT': pal=(g.paleta(r)+[(0,0,0)]*16)[:16]; break
    pal=pal or [(v*17,)*3 for v in range(16)]; pal[0]=(40,90,40)
    px=g.pixels(g.recurso(rom,i)); im=Image.new('RGB',(len(px[0]),len(px))); im.putdata([pal[c] for row in px for c in row])
    if im.width>256: im=im.crop((0,0,256,im.height))
    if im.height>96: im=im.crop((0,0,im.width,96))
    ims.append((i,im))
cols=3; cw=270; rh=110; rows=(len(ims)+cols-1)//cols
s=Image.new('RGB',(cols*cw,rows*rh),'white'); d=ImageDraw.Draw(s)
for k,(i,im) in enumerate(ims):
    x,y=(k%cols)*cw,(k//cols)*rh; d.text((x,y),str(i),fill='red'); s.paste(im,(x,y+10))
s.save(sys.argv[3]); print('novos:',novos)
open(sys.argv[2],'a').write(' '.join(map(str,novos))+'\n')
