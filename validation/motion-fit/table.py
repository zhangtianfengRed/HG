"""Encode the checked sparse records for the editor; --write installs the table."""
from fit import *
import io,uuid

table=A/'GearBake/ManakaContacts.bytes'
def rows():return list(csv.DictReader((D/'inventory.csv').open(encoding='utf-8-sig')))
def num(f):return struct.unpack('<i',f.read(4))[0]
def encode(s):
    data=s.encode('utf8')
    n=len(data);buf=bytearray()
    while n>=128:
        buf.append((n&127)|128);n>>=7
    return bytes(buf)+bytes([n])+data

def build():
    with (D/'fitting.bytes').open('rb') as f:
        assert num(f)==1
        count=num(f)
        records={}
        for _ in range(count):
            length,size=num(f),num(f)
            name=f.read(length).decode('utf8')
            assert name not in records
            raw=io.BytesIO(f.read(size))
            r=read(A.parent/name);x,_,_,tri=load(r)
            n,p,q,k=struct.unpack('<4i',raw.read(16))
            assert n==len(x)
            # Include rest positions for exact vertex identity checks at import.
            records[name]=block=bytearray(struct.pack('<4i',n,p,q,k))
            for total,width in ((p,20),(q,13),(k,0)):
                for j in range(total):
                    v=num(raw);assert 0<=v<n
                    block+=struct.pack('<i3f',v,*x[v])+raw.read(width)
            assert not raw.read() and len(block)==16+p*36+q*29+k*16
        assert not f.read()
    assert set(records)=={row['path'] for row in rows() if row['status']=='pass'}
    offset=8+sum(len(encode(key))+4 for key in records)
    data=bytearray(struct.pack('<ii',1,count))
    for key,block in records.items():
        data+=encode(key)+struct.pack('<i',offset);offset+=len(block)
    data+=b''.join(records.values())
    assert len(data)==offset
    return data

def decode():
    f=io.BytesIO(table.read_bytes())
    assert num(f)==1
    directory={}
    for _ in range(num(f)):
        length=0;shift=0
        while True:
            b=f.read(1)[0];length|=(b&127)<<shift;shift+=7
            if b<128:break
        name=f.read(length).decode()
        directory[name]=num(f)
    for path,offset in directory.items():
        assert f.tell()==offset
        r=read(A.parent/path);x,i,b,tri=load(r)
        n,p,q,k=struct.unpack('<4i',f.read(16))
        assert n==len(x)
        def vertex():
            index,*xyz=struct.unpack('<i3f',f.read(16))
            assert 0<=index<n and np.array_equal(x[index],xyz)
            return index
        skin={};shapes={};pins=set()
        for _ in range(p):
            j=vertex()
            idx=struct.unpack('<4B',f.read(4));weights=struct.unpack('<4f',f.read(16))
            assert max(idx)<78 and abs(sum(weights)-1)<1.e-6 and min(weights)>=0
            assert all(weights[l]>=weights[l+1] for l in range(3))
            skin[j]=(idx,weights)
        for _ in range(q):
            j=vertex();axis,*delta=struct.unpack('<B3f',f.read(13))
            assert axis in (0,2,3,4,5,6,7) and np.isfinite(delta).all() and np.linalg.norm(delta)<.04
            shapes[j,axis]=delta
        for _ in range(k):pins.add(vertex())
        assert (len(skin),len(shapes),len(pins))==(p,q,k)
        yield path,skin,shapes,pins
    assert not f.read()

if __name__=='__main__':
    data=build()
    if '--write' in sys.argv:
        table.write_bytes(data)
        ident=uuid.uuid5(uuid.NAMESPACE_URL,'Manaka/gear/GearBake/ManakaContacts.bytes').hex
        Path(str(table)+'.meta').write_text('fileFormatVersion: 2\nguid: '+ident+'\nTextScriptImporter:\n  externalObjects: {}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n',encoding='utf-8')
    assert table.read_bytes()==data
    print('Editor table',len(data),'bytes. Meshes checked',len(list(decode())))

