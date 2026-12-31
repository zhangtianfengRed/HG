from surface import *
import ast
def readrows(path):return list(csv.reader(open(path,encoding='utf-8-sig',newline='')))
report=json.loads(text(Z/'live-check.json'));assert report['live']
common=readrows(P/'服装资源明细.csv')
atelier=P/'validation/atelier'
newrows=readrows(atelier/'inventory.csv')[1:]
assert [r for r in common if r[0]=='Atelier']==newrows
for rel,sig in readrows(atelier/'manifest.csv')[1:]:assert digest(A/rel)==sig,rel
for row in newrows:
    assert len(row)==12
    for field in (3,4,9):
        assert (P/row[field].split('#')[0]).is_file(),row[field]
print('Atelier',len(newrows),'inventory rows')
common=[r for r in common if r[0]!='Atelier']
cast=P.parent/'hypnoworker'/'evidence'
nrows=readrows(cast/'cast-inventory.csv')[1:]
assert [r for r in common if r[0]=='HypnoCast']==nrows
for rel,sig in readrows(cast/'cast-manifest.csv')[1:]:assert digest(A/rel)==sig
for row in nrows:
    assert len(row)==12
    for field in (3,4,10):
        if row[field]:assert (P/row[field].split('#')[0]).is_file()
print('HypnoCast',len(nrows),'inventory rows')
common=[r for r in common if r[0]!='HypnoCast']
lr=P.parent/'love-room'/'evidence'
nrows=readrows(lr/'inventory.csv')[1:]
assert [r for r in common if r[0]=='LoveRoom']==nrows
for rel,sig in readrows(lr/'manifest.csv')[1:]:assert digest(A/rel)==sig
for row in nrows:
    assert len(row)==12
    for field in (3,4,10):
        if row[field]:assert (P/row[field].split('#')[0]).is_file()
print('LoveRoom',len(nrows),'inventory rows')
common=[r for r in common if r[0]!='LoveRoom']
ntr=P.parent/'ntr-master'/'evidence'
nrows=readrows(ntr/'inventory.csv')[1:]
assert [r for r in common if r[0]=='NTRMaster']==nrows
for rel,sig in readrows(ntr/'manifest.csv')[1:]:assert digest(A/rel)==sig
for row in nrows:
    assert len(row)==12
    for field in (3,4,10):
        if row[field]:assert (P/row[field].split('#')[0]).is_file()
print('NTRMaster',len(nrows),'inventory rows')
common=[r for r in common if r[0]!='NTRMaster']
hotel=readrows(P.parent/'lovehotel/evidence/inventory.csv')[1:]
assert [r for r in common if r[0]=='LoveHotel']==hotel
for rel,sha in readrows(P.parent/'lovehotel/evidence/manifest.csv')[1:]:assert digest(A/rel)==sha
for r in hotel:
    assert len(r)==12
    for field in (3,4,10):
        if r[field]:assert (P/r[field].split('#')[0]).is_file()
print('LoveHotel',len(hotel),'inventory rows')
common=[r for r in common if r[0]!='LoveHotel']
shop=readrows(P.parent/'hypnoworker/evidence/shop-index.csv')[1:]
assert [r for r in common if r[0]=='HypnoWorker-Shop']==shop
assert [r[3].split('#')[1] for r in shop]==[i['key'] for i in cat('HypnoWorker/Shop')['items']]
common=[r for r in common if r[0]!='HypnoWorker-Shop']
print('HypnoWorker-Shop',len(shop),'inventory rows')
prev=readrows(Z/'before'/P.name/'服装资源明细.csv')
assert len(common)==len(prev)+14 and all(len(x)==12 for x in common)
assert [x for x in common if x[0] not in srcs]==[x for x in prev if x[0] not in srcs]
for s in srcs:
    root=P.parent/s.lower()
    items=views(cat(s))
    for row in common:
        if row[0]!=s or '/meshes.rxb#' not in row[4]:continue
        path,key=row[4].split('#')
        assert (P/path).is_file()
        if key not in ('skin','face'):assert ('/Native/' in path)!=items[key]['floor']
        if row[10]:assert (P/row[10].split('#')[0]).is_file()
    manifest=readrows(root/'evidence/manifest.csv')[1:]
    for path,sha in manifest:assert digest(A/path)==sha
    assert sum('Native' in file for file,sha in manifest)==5
    print(s,len(manifest),'hashes',sum(x[0]==s for x in common),'rows')
for path in [P/'STATUS.md',P/'服装来源索引.md',Z/'README.md',P/'Roxanne接入说明.md',P/'HypnoWorker接入说明.md',P.parent/'roxanne/STATUS.md',P.parent/'hypnoworker/STATUS.md']:
    for link in re.findall(r'\]\(([^)]+)\)',text(path)):
        if not link.startswith(('http','#')) and not (path.parent/link.split('#')[0]).exists():print('missing link',path.name,link)
for k in ['SourceWardrobe.cs','SourceWardrobeActor.cs','GearLab.cs']:
    assert digest(Z/'review'/k)==digest(A/'Restored'/k)
for name in ['validation/mission-probe/movement/applied.csv','validation/mission-probe/plus-assets.csv','validation/player/Seleka接入文件.csv']:
    for row in readrows(P/name)[1:]:
        if row and row[0].endswith('GearLab.cs'):assert digest(A/row[0])==row[1]
for k,n in [('fit-results.csv',657),('area-risk.csv',600),('shoe-sock.csv',764)]:
    rows=readrows(Z/k);assert len(rows)-1==n
r=[a for a in json.loads(text(Z/'fit-summary.json')) if a['slot'] not in ['outer','other']]
for name in ['count','old_inside','final_inside','samples']:print(name,sum(t[name] for t in r))
print('verified',len(common)-1,'inventory rows')

