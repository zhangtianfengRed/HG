from pathlib import Path
import re, collections

ROOT = Path('D:/rev/projects/secret-flasher-manaka')
proj = ROOT / 'recreation/Recovered/Assets'

db_dist = collections.Counter()
coll_used = 0
for ext in ('*.prefab', '*.unity'):
    for p in proj.rglob(ext):
        t = p.read_text(encoding='utf-8', errors='ignore')
        c = t.count('guid: 905d812fdcfac0b284dc07ceaad98046')
        if c:
            db_dist[str(p.relative_to(proj))] = c
        for b in t.split('--- !u!'):
            if 'guid: 905d812fdcfac0b284dc07ceaad98046' in b and 'm_Script:' in b:
                m = re.search(r'm_Colliders:\s*\n(\s*-\s*\{fileID: [1-9]\d*\}[^\n]*\n)+', b)
                if m:
                    coll_used += 1
print('DynamicBone by file:', db_dist.most_common(25))
print('DynamicBone blocks with non-empty m_Colliders:', coll_used)

for rel in ['zzz-externalencryptasset/Player.prefab', 'zzz-externalencryptasset/Manustia.prefab']:
    p = proj / rel
    if not p.exists():
        continue
    txt = p.read_text(encoding='utf-8')
    gos, trs = {}, {}
    for b in txt.split('--- !u!')[1:]:
        m = re.match(r'(\d+) &(\d+)', b)
        if not m:
            continue
        typ, fid = int(m.group(1)), m.group(2)
        if typ == 1:
            nm = re.search(r'm_Name: (.*)', b)
            gos[fid] = nm.group(1).strip() if nm else ''
        elif typ == 4:
            go = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
            trs[fid] = gos.get(go.group(1), '?') if go else '?'
    for b in txt.split('--- !u!')[1:]:
        if 'guid: c8047ffc0374a0ecb0a4930017634acb' in b and 'm_Script:' in b:
            print(rel, 'ChainIK on GO:', trs.get(re.search(r'm_GameObject: \{fileID: (\d+)\}', b).group(1)))
            for k in ['m_Root', 'm_Tip', 'm_Target']:
                fid = re.search(k + r': \{fileID: (\d+)\}', b).group(1)
                print('  ', k, fid, trs.get(fid, '(external/missing)'))
        if 'guid: 6957879a97d0b49978289c96469835a6' in b and 'm_Script:' in b:
            print(rel, 'Rig on GO:', trs.get(re.search(r'm_GameObject: \{fileID: (\d+)\}', b).group(1)))
        if 'guid: 3505f617ee53c82e3a2499d2d39b71db' in b and 'm_Script:' in b:
            print(rel, 'RigBuilder on GO:', trs.get(re.search(r'm_GameObject: \{fileID: (\d+)\}', b).group(1)))
    # root names of DynamicBone on Player
    dbr = []
    for b in txt.split('--- !u!')[1:]:
        if 'm_Script:' in b and 'guid: 905d812fdcfac0b284dc07ceaad98046' in b:
            en = re.search(r'm_Enabled: (\d)', b).group(1)
            rt = re.search(r'm_Root: \{fileID: (\d+)\}', b)
            nm = trs.get(rt.group(1), '?') if rt else '?'
            dbr.append((en, nm))
    print(rel, 'DynamicBone roots (enabled, rootName):', dbr[:40], 'total', len(dbr))

vc_meta = proj / 'Restored/VolumeController.cs.meta'
if vc_meta.exists():
    vg = re.search(r'guid: ([0-9a-f]{32})', vc_meta.read_text()).group(1)
    for sp in list(proj.rglob('*.unity')) + list(proj.rglob('*.prefab')):
        st = sp.read_text(encoding='utf-8', errors='ignore')
        for b in st.split('--- !u!')[1:]:
            if vg in b and 'm_Script:' in b:
                print('VolumeController in', sp.name, b[:1000])

# find RigBuilder.cs in extracted rigging package
for rb in (ROOT / 'analysis/tmp_pkg/rigging').rglob('RigBuilder.cs'):
    print('RigBuilder path:', rb)
    rtxt = rb.read_text(encoding='utf-8', errors='ignore')
    for m in re.finditer(r'(void (Start|Awake|OnEnable|OnDisable)|public void Build\(|m_RigLayers)', rtxt):
        print('  ', rtxt[max(0, m.start()-40):m.end()+120].replace('\n', ' '))
