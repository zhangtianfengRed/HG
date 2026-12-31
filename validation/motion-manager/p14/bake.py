"""Build a separate local P14 pack. Run from D: with python -B bake.py --write."""
from pathlib import Path
import copy, hashlib, json, struct, sys, uuid
import UnityPy

here = Path(__file__).resolve().parent
root = here.parents[2]
assets = root/'recreation/Recovered/Assets'
folder = assets/'StreamingAssets/HypnoWorker'
original = folder/'hypnoworker_motion_0'
output = folder/'Appearance/p14_motion'
states = {92:[13787], 93:[13786], 94:[13705,13857], 95:[13856], 96:[13787]}
ids = list(dict.fromkeys(sum(states.values(), [])))
paths = {i:'assets/hypnoworker/clip%03d.anim'%n for n,i in enumerate(ids,99)}
# Unity human muscle space already accounts for left/right axis signs.
# Match upper-arm swing/twist, leaving both elbows, wrists and fingers animated.
# Open both arms just enough to separate the knuckles on ManustiaAvatar.
offset = .37
channels = {81:(90,0.), 82:(91,offset), 83:(92,0.), 91:(91,offset)}

def records(data):
    pos = 0
    while pos < len(data):
        time,count = struct.unpack_from('<fi', data, pos)
        pos += 8
        frame = {}
        for _ in range(count):
            key, = struct.unpack_from('<i', data, pos)
            frame[key] = pos+4
            pos += 20
        assert len(frame)==count
        yield time,frame
    assert pos == len(data)

def fit(clip):
    result = copy.deepcopy(clip)
    m = result['m_MuscleClip']
    d = m['m_Clip']['data']
    assert not m['m_ValueArrayReferencePose'] and not d['m_DenseClip']['m_CurveCount']
    index = m['m_IndexArray']
    for k in range(79,97):
        binding = result['m_ClipBindingConstant']['genericBindings'][index[k]]
        assert binding['attribute']==k and binding['typeID']==95 and binding['customType']==8
    streamed = d['m_StreamedClip']
    count = streamed['curveCount']
    const = d['m_ConstantClip']['data']
    raw = struct.pack('<%dI'%len(streamed['data']), *streamed['data'])
    buf = bytearray(raw)
    shifts = {}
    for k,(src,add) in channels.items():
        dst,origin = index[k],index[src]
        assert (dst<count)==(origin<count)
        m['m_ValueArrayDelta'][dst] = {n:v+add for n,v in clip['m_MuscleClip']['m_ValueArrayDelta'][origin].items()}
        if dst<count:
            shifts[dst] = (origin,add)
        else:
            const[dst-count] = const[origin-count]+add
    # All matching streamed curves have identical key times, including the
    # initial sentinel. Copy cubic coefficients verbatim, changing only value.
    for time,frame in records(raw):
        for dst,(src,add) in shifts.items():
            assert (dst in frame)==(src in frame)
            if dst not in frame: continue
            a,b,c,value = struct.unpack_from('<4f',raw,frame[src])
            struct.pack_into('<4f',buf,frame[dst],a,b,c,value+add)
    streamed['data'] = list(struct.unpack('<%dI'%(len(buf)//4),buf))
    return result

def bake():
    env = UnityPy.load(str(original))
    ab = next(o for o in env.objects if o.type.name=='AssetBundle')
    file = ab.assets_file
    name = 'manaka_hypnoworker_p14'
    cab = 'CAB-'+uuid.uuid5(uuid.NAMESPACE_URL,'gearlab/'+name).hex
    file.name = cab
    env.file.files = {cab:file}
    bundle = ab.read_typetree()
    bundle['m_Name'] = bundle['m_AssetBundleName'] = name
    entries = dict(bundle['m_Container'])
    bundle['m_Container'],bundle['m_PreloadTable'] = [],[]
    keep = {ab.path_id}
    for path in paths.values():
        entry = entries[path]
        assert entry['preloadSize']==1 and not entry['asset']['m_FileID']
        entry['preloadIndex'] = len(bundle['m_PreloadTable'])
        bundle['m_Container'].append((path,entry))
        bundle['m_PreloadTable'].append(entry['asset'])
        obj = file.objects[entry['asset']['m_PathID']]
        keep.add(obj.path_id)
        obj.save_typetree(fit(obj.read_typetree()))
    file.objects = {k:v for k,v in file.objects.items() if k in keep}
    ab.save_typetree(bundle)
    payload = env.file.save(packer='original')
    verify = UnityPy.load(payload)
    assert set(verify.container)==set(paths.values()) and len(verify.objects)==6
    output.write_bytes(payload)
    meta = Path(str(output)+'.meta')
    if not meta.exists():
        guid = uuid.uuid5(uuid.NAMESPACE_URL,'gearlab/'+output.relative_to(assets).as_posix()).hex
        meta.write_text(f'fileFormatVersion: 2\nguid: {guid}\nDefaultImporter:\n  externalObjects: {{}}\n',encoding='utf8')
    print(output,len(payload),hashlib.sha256(payload).hexdigest())

if __name__=='__main__':
    if sys.argv[1:]!=['--write']: raise SystemExit('Use --write to rebuild the fitted pack')
    bake()
