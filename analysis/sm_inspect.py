from pathlib import Path
import UnityPy,csv,re
base=Path('../secret-missions')
def load(n):
    return list(csv.DictReader((base/'analysis'/(n+'.csv')).open(encoding='utf-8-sig')))
clips=[x for x in load('动画片段') if 'StarterAssetsThirdPerson' in x['引用方']]
clothes=[x for x in load('模型与挂点') if x['分类']=='穿戴']
files=['level2','sharedassets0.assets','sharedassets1.assets','sharedassets2.assets']
env=UnityPy.load(*[str(base/'extracted'/f) for f in files])
objects={o.assets_file.name+':'+str(o.path_id):o for o in env.objects}

