"""Recheck final resolved clip ranges, including slices backed by the same asset."""
import csv,re
import numpy as np
import UnityPy
from scan import sources,groups,here,assets,curves
from verify import shell,read
def run():
    ward=read(assets/'Restored/SourceWardrobe.cs')
    with (here/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow('source id clip side pack count missing inside peak_ms score longest_deep'.split())
        for src in sources:
            lookup={}
            if src in ('LoveRoom','HypnoWorker'):
                body=ward.split('if(local!=null && source=="'+src+'"){')[1].split('}')[0]
                for file,ids in re.findall(r'UseArmFit\("([^"]+)",([^)]+)\);',body):
                    for cid in re.findall(r'"([^"]+)"',ids):lookup[cid]=file
            if src=='Missions':
                for n in (390,499):lookup['sharedassets1.assets:'+str(n)]='ArmFit.bytes'
            count=0
            for fn,group in groups(src).items():
                refs={}
                for path,clips in group.items():
                    for c in clips:
                        file=fn.parent/lookup.get(c['id'],fn.name)
                        if file not in refs:
                            pack=UnityPy.load(str(file))
                            refs[file]=pack.container
                            if file.name=='Motions.bytes':refs[file]={r.read().m_Name:r for r in pack.container.values()}
                        obj=refs[file][path].read_typetree()
                        sample,keys=curves(obj)
                        m=obj['m_MuscleClip']
                        lo=c.get('begin',0)
                        hi=c.get('finish',0) or m['m_StopTime']-m['m_StartTime']
                        t=np.linspace(lo,hi,max(2,int(np.ceil((hi-lo)*120))+1))
                        u=sample(t+m['m_StartTime'])
                        for s in [0,1]:
                            score=shell(u,s)
                            deep=np.flatnonzero(score>.15)
                            lengths=[len(r) for r in np.split(deep,np.flatnonzero(np.diff(deep)>1)+1)]
                            out.writerow([src,c['id'],c['name'],'LR'[s],file.name,len(t),keys[9*s:9*s+9].count(-1),
                                (score>0).sum(),round(t[np.argmax(score)]*1000),round(score.max(),4),max(lengths)])
                        count+=1
            print(src,count,flush=True)
if __name__=='__main__':run()
