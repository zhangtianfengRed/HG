from sm_inspect import *
from collections import Counter
import zlib
faces={}
for k,o in objects.items():
    if o.type.name=='Mesh' and re.search('face|body|eye|head',o.peek_name(),re.I):
        m=o.read()
        if m.m_Shapes and len(m.m_Shapes.channels)>20:
            print(k,m.m_Name,len(m.m_Shapes.channels))
            for c in m.m_Shapes.channels:faces[c.nameHash]=c.name
for r in clips:
    if r['片段名'] not in ('Pose Eye Close','Expression_Flustered','Vibrator','Covering Breasts','Pose Mouth Smile'):continue
    a=objects[r['资源ID']].read()
    bb=a.m_ClipBindingConstant.genericBindings
    print(a.m_Name,Counter((x.typeID,x.customType,x.path)for x in bb),[(x.attribute,faces.get(x.attribute)) for x in bb[:8]])
print('sample',[(k,v,zlib.crc32(v.encode())) for k,v in list(faces.items())[:4]])
print([v for v in objects["sharedassets0.assets:670"].read().m_TOS if v[0] in (3550333036,1434118621,162173419)])
