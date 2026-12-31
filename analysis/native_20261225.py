from pathlib import Path
import sys,struct,ctypes
sys.path.insert(0,'D:/rev/tools/python-unity')
import pefile
d=Path(Path('input/source.txt').read_text().strip())
b=(d/'SecretFlasherManaka_Data/il2cpp_data/Metadata/global-metadata.dat').read_bytes()
pe=pefile.PE(str(d/'GameAssembly.dll'),fast_load=True)
base=pe.OPTIONAL_HEADER.ImageBase
def read(a,n):return pe.get_data(a-base,n)
def q(a):return struct.unpack('<Q',read(a,8))[0]
reg=0x182544c90

import bisect, re, functools
@functools.lru_cache(None)
def name(i):
    start=431960+i
    return b[start:b.index(b'\0',start)].decode()
mods={}
for i in range(77):
    a=q(q(reg+128)+8*i)
    mods[read(q(a),160).split(b'\0')[0].decode()]=q(a+16)
types={}
for i in range(77):
    nm,_,start,count=struct.unpack_from('<4I',b,9365852+i*40)
    for t in range(start,start+count):
        s=8396620+t*88
        cl,ns=struct.unpack_from('II',b,s)
        types[t]=(name(nm),name(ns)+'.'+name(cl))
methods={}
byaddr={}
for i in range(82240):
    nm,t,_,_,_,_,tok=struct.unpack_from('<7I',b,2281884+i*36)
    mod,cl=types[t]
    table=mods[mod]
    if not table:continue
    addr=q(table+8*((tok&0xffffff)-1))
    if not addr:continue
    label=cl+'::'+name(nm)
    methods[i]=(addr,label)
    byaddr.setdefault(addr,[]).append(label)
addresses=sorted(byaddr)
lib=ctypes.CDLL('D:/rev/tools/assetripper-2.0.0/capstone.dll')
assert lib.cs_version(None,None)==1024
class Ins(ctypes.Structure):
    _fields_=[('id',ctypes.c_uint),('address',ctypes.c_uint64),('size',ctypes.c_uint16),('bytes',ctypes.c_byte*16),('mnemonic',ctypes.c_char*32),('args',ctypes.c_char*160),('detail',ctypes.c_void_p)]
handle=ctypes.c_size_t()
assert lib.cs_open(3,8,ctypes.byref(handle))==0
meta=0x1829aad80
def classof(idx):
    ptr=q(q(meta+56)+8*idx)
    return types.get(q(ptr)&0xffffffff,('','?'))[1]
def fields(t):
    s=8396620+t*88
    start=struct.unpack_from('I',b,s+32)[0]
    count=struct.unpack_from('H',b,s+68)[0]
    offsets=q(q(meta+88)+8*t)
    for i in range(count):
        nm,ty,tok=struct.unpack_from('III',b,7171064+12*(start+i))
        print(hex(struct.unpack('<I',read(offsets+4*i,4))[0]),name(nm),classof(ty))
def annotate(a):
    try:
        v=q(a)
        if not v&1 or v>0xffffffff:return ''
        i=(v>>1)&0xfffffff
        kind=v>>29
        if kind==1:return classof(i)
        if kind==3:return methods[i][1]
        if kind==5:
            n,p=struct.unpack_from('II',b,256+i*8)
            return repr(b[97336+p:97336+p+n].decode())[:120]
    except (KeyError,IndexError,struct.error,ValueError,pefile.PEFormatError):pass
    return ''
def dis(addr):
    idx=bisect.bisect_right(addresses,addr)
    end=addresses[idx] if idx<len(addresses) else addr+4096
    blob=read(addr,min(end-addr,16384))
    ptr=ctypes.POINTER(Ins)()
    n=lib.cs_disasm(handle,blob,len(blob),ctypes.c_uint64(addr),0,ctypes.byref(ptr))
    for ins in ptr[:n]:
        op,args=ins.mnemonic.decode(),ins.args.decode()
        if op=='int3':break
        if op in ('call','jmp') and args.startswith('0x'):
            args+=' '+byaddr.get(int(args,16),[''])[0]
        rip=re.search(r"rip \+ (0x[0-9a-f]+)",args)
        if rip:args+=" "+annotate(ins.address+ins.size+int(rip[1],16))
        print('%x'%ins.address,op,args)
    lib.cs_free(ptr,n)
if __name__=='__main__':
    for i,(addr,label) in methods.items():
        if re.search(sys.argv[1],label):
            print(i,hex(addr),label)
            if len(sys.argv)>2:dis(addr)


