from pathlib import Path
import csv,hashlib,UnityPy
folder=Path('validation/mission-probe')
base=Path('../secret-missions/analysis')
rows=[r for r in csv.DictReader((base/'动画片段.csv').open(encoding='utf-8-sig')) if 'StarterAssetsThirdPerson' in r['引用方'] and r['分类'] in ('换装','外套开合','拾取与携带')]
env=UnityPy.load(str(folder/'slots'))
assert len(rows)==30
for o in env.objects:
    if o.type.name!='AnimationClip':
        assert o.type.name=='AssetBundle'
        continue
    r=rows[int(o.peek_name()[4:])]
    b=(base/r['原始数据']).read_bytes()
    assert hashlib.sha256(b).hexdigest()==r['SHA256']
    o.set_raw_data(b)
assert any(o.type.name=='AssetBundle' for o in env.objects)
raw=env.file.save(packer='original')
test=UnityPy.load(raw)
check=[o.read().m_Name for o in test.objects if o.type.name=='AnimationClip']
assert sorted(check)==sorted(r['片段名'] for r in rows)
(folder/'probe.bundle').write_bytes(raw)
print('Verified',len(check),len(raw))


