import sys,capstone,struct
d=open(sys.argv[1],'rb').read()
a=int(sys.argv[2],16); n=int(sys.argv[3],16)
md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB); md.skipdata=True
for ins in md.disasm(d[a:a+n],0x08000000+a):
    extra=''
    if ins.mnemonic=='ldr' and 'pc' in ins.op_str:
        try:
            off=int(ins.op_str.split('#')[-1].rstrip(']'),16)
            lit=((ins.address+4)&~3)+off-0x08000000
            extra='  ; =0x%08x'%struct.unpack_from('<I',d,lit)[0]
        except: pass
    print('%08x: %-8s %s%s'%(ins.address,ins.mnemonic,ins.op_str,extra))
