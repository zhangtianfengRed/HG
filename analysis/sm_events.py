from sm_inspect import *
from collections import Counter
folder=Path('validation/mission-probe')
sample=list(csv.DictReader((folder/'sample.csv').open(encoding='utf-8-sig')))
picked=[r for r in clips if r['分类'] in ('换装','外套开合','拾取与携带')]
assert len(sample)==len(picked)==30
count=Counter()
with (folder/'events.csv').open('w',encoding='utf-8-sig',newline='') as out:
    w=csv.writer(out)
    w.writerow(['资源ID','分类','名称','时长','Humanoid','变化骨数','曲线组件类型ID','秒','事件','整数','浮点','字符串'])
    for s,r in zip(sample,picked):
        a=objects[r['资源ID']].read()
        assert a.m_Name==s['name'] and int(s['events'])==len(a.m_Events) and s['human']=='True'
        bindings=Counter(b.typeID for b in a.m_ClipBindingConstant.genericBindings)
        count.update(bindings.keys())
        row=[r['资源ID'],r['分类'],s['name'],s['length'],s['human'],s['animatedBones'],str(dict(bindings))]
        if not a.m_Events:w.writerow(row+['']*5)
        for e in a.m_Events:
            w.writerow(row+[round(e.time,5),e.functionName,e.intParameter,e.floatParameter,e.data])
        if a.m_Name in ('Shirt Dress New','Gathering Animation New','Pull Hoodie','Socks Strip'):
            print(a.m_Name,bindings,Counter(e.functionName for e in a.m_Events))
print(count)
print('all three',sum(1 for x in load('衣柜') if all(x[k] for k in ('穿戴OBJ','掉落OBJ','手持OBJ'))))
print('player',objects['level2:4242'].read().m_Avatar.read().m_Name)

