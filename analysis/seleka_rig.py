from pathlib import Path
import re,shutil
src=Path('recreation/Recovered/Assets/zzz-externalencryptasset')
dst=Path('validation/BindProbe/Assets')
s=(src/'Player.prefab').read_text()
objs={k:(typ,v) for typ,k,v in re.findall(r'--- !u!(\d+) &(\d+)\n(.*?)(?=--- !u!|\Z)',s,re.S)}
anim='95975431245313451'
skin='137606111141891959'
root='1884547391421755'
def field(k,n):return re.search(n+r': \{fileID: (\d+)',objs[k][1])[1]
def tr(g):return field(g,'component')
def go(t):return field(t,'m_GameObject')
need={anim,skin}
for t in [tr(field(skin,'m_GameObject'))]+re.findall(r'fileID: (\d+)',objs[skin][1].split('m_Bones:')[1].split('  m_BlendShapeWeights')[0]):
 while t!='0':
  g=go(t);need.update((g,t))
  if g==root:break
  t=field(t,'m_Father')
result='%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n'
for k,(typ,v) in objs.items():
 if k not in need:continue
 if typ in ('1','4'):
  v=re.sub(r'^  - (?:component: )?\{fileID: (\d+)\}\n',lambda m:m[0] if m[1] in need else '',v,flags=re.M)
  v=v.replace('  m_Children:\n  m_Father:', '  m_Children: []\n  m_Father:')
  if k==tr(root):v=re.sub('  m_Father: .*','  m_Father: {fileID: 0}',v)
 if k==skin:
  v=re.sub(r'  m_Materials:\n(?:  - .*\n)+','  m_Materials: []\n',v)
  v=v.replace('50d6063ef7ae8ff4892ddbf5bfac058e',re.search('guid: (\\w+)',(dst/'Body.asset.meta').read_text())[1])
 if k==anim:v=re.sub('  m_Controller: .*','  m_Controller: {fileID: 0}',v)
 result+=f'--- !u!{typ} &{k}\n'+v
(dst/'SelekaTestRig.prefab').write_text(result,encoding='utf8')
for suffix in ('asset','asset.meta'):
 f=src/'trial/selestia'/('ManustiaAvatar.'+suffix)
 shutil.copyfile(f,dst/f.name)
print(len(need),'objects')

