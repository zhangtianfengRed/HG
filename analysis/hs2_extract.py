"""Read local clothing bundles as data only. Never unpack archive paths or load mod code."""
import sys, json, zipfile, math, argparse, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools/python-unity'))
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler

def bundles(path):
    limit=512*1024**2
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            files=[x for x in z.infolist() if x.filename.lower().endswith(('.unity3d','.bundle','.assetbundle'))]
            if sum(x.file_size for x in files)>limit*2 or len(files)>256: raise ValueError('Archive exceeds 1 GiB or 256 bundles')
            for f in files:
                if f.file_size>limit: raise ValueError('Bundle exceeds 512 MiB')
                yield f.filename,z.read(f)
    else:
        if path.stat().st_size>limit: raise ValueError('Bundle exceeds 512 MiB')
        yield path.name,path.read_bytes()

def renderers(env):
    for o in env.objects:
        if o.type.name not in ('SkinnedMeshRenderer','MeshRenderer'): continue
        r=o.read()
        go=r.m_GameObject.read()
        if o.type.name=='SkinnedMeshRenderer': ptr=r.m_Mesh
        else: ptr=next((x.component.read().m_Mesh for x in go.m_Component if x.component.type.name=='MeshFilter'),None)
        if not ptr or not ptr.m_PathID:continue
        yield go,r,ptr

def rotation(go):
    q=(0.,0.,0.,1.)
    p=next(x.component for x in go.m_Component if x.component.type.name=='Transform')
    for _ in range(128):
        if not p.m_PathID: return q
        t=p.read()
        a,b,c,d=(getattr(t.m_LocalRotation,k) for k in 'xyzw')
        x,y,z,w=q
        q=(d*x+a*w+b*z-c*y,d*y+b*w+c*x-a*z,d*z+c*w+a*y-b*x,d*w-a*x-b*y-c*z)
        p=t.m_Father
    raise ValueError('Invalid transform chain')

def texture(ptr,out,i):

    meta=dict(file='',sx=1,sy=1,ox=0,oy=0)
    if not ptr or not ptr.m_PathID:return meta
    try:
        mat=ptr.read()
        props=dict(mat.m_SavedProperties.m_TexEnvs)
        colors=dict(mat.m_SavedProperties.m_Colors)
        floats=dict(mat.m_SavedProperties.m_Floats)
        def image(tex):
            if tex.m_Width*tex.m_Height>33554432:raise ValueError('texture too large')
            return tex.image.convert('RGBA')
        def direct(key):
            p=props.get(key)
            if p and p.m_Texture.m_PathID:
                try:return p.m_Texture.read()
                except Exception as e:print(key,e,file=sys.stderr)
        base=None
        for key in ('_MainTex','_BaseMap','_BaseColorMap','_MainTex1'):
            base=direct(key)
            if base:
                p=props[key]
                meta.update(sx=p.m_Scale.x,sy=p.m_Scale.y,ox=p.m_Offset.x,oy=p.m_Offset.y)
                break
        stem=mat.m_Name.lower().replace('cf_m_','cf_').removeprefix('m_')
        if base and base.m_Name.lower().endswith('_t'):stem=base.m_Name.lower()[:-2]
        def sibling(suffix):
            found=[]
            for o in mat.object_reader.assets_file.objects.values():
                if o.type.name=='Texture2D' and o.peek_name().lower()==stem+suffix:found.append(o)
            return found[0].read() if len(found)==1 else None
        if not base:base=sibling('_t')
        if base:
            img=image(base)
            img.save(out/f'tex{i}.png')
            meta['file']=f'tex{i}.png'
            mask=direct('_ColorMask') or direct('_ColorMaskTex') or sibling('_mc')
            if not mask and base.m_Name.lower().endswith('_t_2'):
                stem=base.m_Name.lower()[:-4]
                mask=sibling('_mc')
            meta['surface']=True
            meta['palette']=[]
            for suffix in ('','2','3','4'):
                col=colors.get('_Color'+suffix)
                meta['palette'].extend([col.r,col.g,col.b] if col else [1.,1.,1.])
                meta['palette'].extend([floats.get('_Metallic'+suffix,0),floats.get('_Glossiness'+suffix,.4)])
            if mask:
                image(mask).save(out/f'mask{i}.png')
                meta['masked']=True
            meta['clip']=img.getchannel('A').getextrema()==(0,255) and (floats.get('_Mode',0)==1 or base.m_Name.startswith(('cf_bra_full_t','cf_bra_meka_t')))
            meta['baseName']=base.m_Name
        for key,kind in [('_BumpMap','bump'),('_MetallicGlossMap','metal'),('_OcclusionMap','ao'),('_DetailGlossMap','detail')]:
            try:
                tex=direct(key)
                if not tex:continue
                im=image(tex)
                if kind=='bump':meta['packed']=int(tex.m_TextureFormat)==12
                if kind=='detail':
                    uv=colors.get('_DetailUV')
                    meta.update(dx=uv.r if uv and uv.r else 1,dy=uv.g if uv and uv.g else 1)
                    im=im.convert('L').convert('RGB')
                im.save(out/f'{kind}{i}.png')
                meta[kind]=True
            except Exception as ex:print(key,ex,file=sys.stderr)
    except Exception as e:print('Texture skipped:',e,file=sys.stderr)
    return meta

def convert(go,r,ptr,out,profile=False):
    mesh=ptr.read()
    h=MeshHandler(mesh)
    h.process()
    if not h.m_Vertices or len(h.m_Vertices)>250000:raise ValueError('Missing or oversized mesh')
    subs=h.get_triangles()
    def flat(rows,n):return [v for row in (rows or []) for v in row[:n]]
    data=dict(rotation=rotation(go),positions=flat(h.m_Vertices,3),uv=flat(h.m_UV0,2),normals=flat(h.m_Normals,3),parts=[])
    # Verify the source rest coordinate frame, independent of renderer names.
    landmarks={'Spine02_s':(0,12.64,0),'LegUp01_s_L':(-.88,9.84,-.30),
        'LegLow01_s_L':(-.88,5.64,-.22),'Foot01_L':(-.88,.96,-.41),
        'ArmUp01_s_L':(-1.30,14.78,-.32),'ArmLow01_s_L':(-3.95,14.78,-.39)}
    hits=0
    for bone,b in zip(getattr(r,'m_Bones',[]) or [],mesh.m_BindPose or []):
        if not bone.m_PathID:continue
        try:name=bone.read().m_GameObject.read().m_Name.removeprefix('cf_J_')
        except Exception:continue
        if name not in landmarks:continue
        x,y,z=landmarks[name]
        residual=[getattr(b,f'e{j}0')*x+getattr(b,f'e{j}1')*y+getattr(b,f'e{j}2')*z+getattr(b,f'e{j}3') for j in range(3)]
        if sum(k*k for k in residual)>.06**2:
            hits=0
            break
        hits+=1
    if hits>=2:data['hs2Rest']=True
    for i,tris in enumerate(subs):
        meta=texture(r.m_Materials[i] if i<len(r.m_Materials) else None,out,i)
        if profile and meta.get('baseName','').startswith('cf_bra_full_t'):
            # Palette inferred from the pack thumbnail, not character-card values.
            meta['palette']=[.135,.155,.205,.12,.43, .68,.055,.07,.18,.52, .01,.8,.92,.16,.63, .96,.96,1.,.08,.39]
            meta['preview']=True
        meta['indices']=flat(tris,3)
        data['parts'].append(meta)
    if not any(x['indices'] for x in data['parts']):raise ValueError('No triangles')
    (out/'mesh.json').write_text(json.dumps(data,allow_nan=False,separators=(',',':')),encoding='utf8')

def run(path,out,selected):
    out.mkdir(parents=True,exist_ok=True)
    items=[]; errors=[]
    profile=False
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            if 'manifest.xml' in archive.namelist() and archive.getinfo('manifest.xml').file_size<65536:
                profile=b'<guid>com.bepinex.krsb210412</guid>' in archive.read('manifest.xml')
    batch=selected=='batch'
    if batch:
        wanted=json.loads((out/'request.json').read_text(encoding='utf-8-sig'))['keys']
        slots={key:i for i,key in enumerate(wanted)}
        results=[dict(error='Missing mesh',digest='') for _ in wanted]
    for index,(name,raw) in enumerate(bundles(path)):
        try:
            if not raw.startswith((b'UnityFS',b'UnityRaw',b'UnityWeb')):raise ValueError('Not a plain Unity bundle')
            env=UnityPy.load(raw)
            for go,r,ptr in renderers(env):
                key=f'{index}:{r.object_reader.path_id}'
                if batch:
                    if key not in slots:continue
                    slot=slots[key]
                    folder=out/str(slot)
                    try:
                        folder.mkdir()
                        convert(go,r,ptr,folder,profile)
                        h=hashlib.sha256()
                        for f in sorted(folder.iterdir()):
                            h.update(f.name.encode())
                            h.update(hashlib.sha256(f.read_bytes()).digest())
                        results[slot]=dict(error='',digest=h.hexdigest())
                    except Exception as exc:
                        results[slot]['error']=str(exc)
                    continue
                if selected==key:
                    convert(go,r,ptr,out,profile)
                    return
                group=''
                try:
                    parent=go.m_Component[0].component.read().m_Father
                    for _ in range(32):
                        if not parent.m_PathID:break
                        node=parent.read()
                        part=node.m_GameObject.read().m_Name
                        if part.startswith('n_clothes'):break
                        if not part.startswith('n_'):group=part
                        parent=node.m_Father
                except Exception:pass
                items.append(dict(key=key,label=name+'  /  '+go.m_Name,group=group))
        except Exception as e:
            if selected and selected.split(':')[0]==str(index):raise
            errors.append(f'{name}: {e}')
    if batch:
        (out/'result.json').write_text(json.dumps(dict(items=results,errors=errors)),encoding='utf8')
        return
    if selected:raise ValueError('Selected mesh unavailable')
    (out/'index.json').write_text(json.dumps(dict(items=items,errors=errors),ensure_ascii=False),encoding='utf8')
    if not items:raise ValueError('No embedded renderer with mesh. '+str(errors[:3]))
    print(len(items),'candidates')
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else '')





