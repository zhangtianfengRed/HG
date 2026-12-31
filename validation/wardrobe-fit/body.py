from pathlib import Path
import os,re,json,struct,csv,hashlib,collections
import numpy as np
Z=Path.cwd();P=Z.parents[1];A=P/'recreation/Recovered/Assets';D=A/'zzz-externalencryptasset/trial/selestia'
srcs=['Roxanne','HypnoWorker']
def text(p):return p.read_text(encoding='utf-8-sig')
def cat(s):return json.loads(text(A/'StreamingAssets'/s/'catalog.json'))
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def asset(n):return text(D/(n+'.asset'))
bones=cat(srcs[0])['bones']

def parse(name):
 b=asset(name)
 n=int(re.search('    m_VertexCount: (\\d+)',b)[1]);raw=bytes.fromhex(re.search(r'    _typelessdata: ([a-fA-F0-9]+)',b)[1])
 channels=re.findall(r'- stream: (\d+)\n      offset: (\d+)\n      format: (\d+)\n      dimension: (\d+)',b)
 stride=sum(int(c[3])*4 for c in channels if c[0]=='0')
 verts=np.ndarray((n,3),np.float32,buffer=raw,offset=0,strides=(stride,4)).astype(float)
 normals=np.ndarray((n,3),np.float32,buffer=raw,offset=12,strides=(stride,4)).astype(float)
 start=sum(((sum(int(c[3]) for c in channels if c[0]==str(j))*4*n+15)//16)*16 for j in range(2))
 lanes=int(channels[12][3])
 w=np.ndarray((n,lanes),np.float32,buffer=raw,offset=start,strides=(lanes*8,4)).astype(float)
 idx=np.ndarray((n,lanes),np.int32,buffer=raw,offset=start+lanes*4,strides=(lanes*8,4)).copy()
 assert np.allclose(w.sum(1),1,atol=1e-4),(name,n,start,w[:2])
 assert idx.max()<78
 tri=np.frombuffer(bytes.fromhex(re.search(r'  m_IndexBuffer: (\w+)',b)[1]),'<u2').astype(int).reshape(-1,3)
 pos=b.split('  m_Shapes:\n')[1].split('  m_BindPose:')[0]
 shapeNames=re.findall(r'    - name: (.*)',pos)
 morph={}
 if shapeNames:
    values=re.findall(r'- vertex: \{x: (.*?), y: (.*?), z: (.*?)\}\n      normal: .*?\n      tangent: .*?\n      index: (\d+)',pos)
    arr=np.array(values,dtype=float)
    for (k,size),label in zip(re.findall(r'- firstVertex: (\d+)\n      vertexCount: (\d+)',pos),shapeNames):
        x=arr[int(k):int(k)+int(size)]
        delta=np.zeros_like(verts)
        if len(x):delta[x[:,3].astype(int)]=x[:,:3]
        morph[label]=delta
 bp=np.array(re.findall(r'e\d\d: (\S+)',b.split('  m_BindPose:\n')[1].split('  m_BoneNameHashes:')[0]),dtype=float).reshape(-1,4,4)
 return verts,normals,w,idx,tri,morph,bp
def preset():
 s=text(A/'zzz-externalencryptasset/Player.prefab')
 sm=next(q for q in s.split('--- !u!') if '50d6063ef7ae8ff4892ddbf5bfac058e' in q and '  m_Bones:' in q)
 return [float(x)*.01 for x in re.findall(r'^  - (-?[\d.]+)$',sm.split('m_BlendShapeWeights:')[-1].split('  m_RootBone:')[0],re.M)]
def current(v,m):
 return v+sum(delta*amt for delta,amt in zip(m.values(),preset()))
def readmesh(data,q,floor=False):
 k=q['offset']
 n=struct.unpack_from('<i',data,k)[0];p=k+4
 def arr(t,c):
    nonlocal p
    v=np.frombuffer(data,dtype=t,count=n*c,offset=p).reshape(n,c)
    p+=v.nbytes;return v.copy()
 x=arr('<f4',3);uv=arr('<f4',2)
 ix=w=None
 if not floor:ix=arr('u1',4);w=arr('<f4',4)
 sub=struct.unpack_from('<i',data,p)[0];p+=4;tri=[]
 for i in range(sub):
    count=struct.unpack_from('<i',data,p)[0];p+=4
    tri.append(np.frombuffer(data,'<i4',count,p).reshape(-1,3));p+=count*4
 assert p==k+q['length']
 return x.astype(float),uv,ix,w,np.vstack(tri)

