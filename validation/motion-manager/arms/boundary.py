"""Cross-check shallow hits against the actual torso mesh at bind pose."""
from scan import here,arm,curves,catalog,stream
import csv,sys,UnityPy,numpy as np
from bake import edges
import os
from pathlib import Path
os.chdir(here.parents[1]/'wardrobe-fit')
sys.path.insert(0,str(Path.cwd()))
import body
v,n,w,ix,tri,m,bp=body.parse('Selestia_body')
v=body.current(v,m)
cen=np.linalg.inv(bp)[:,:3,3]

mesh=(v@bp[2,:3,:3].T+bp[2,:3,3])[tri]
def sidewall(p):
 a=mesh[:,0];b=mesh[:,1]-a;c=mesh[:,2]-a
 q=p-a
 den=b[:,1]*c[:,2]-c[:,1]*b[:,2]
 with np.errstate(invalid='ignore',divide='ignore'):
  k=(q[:,1]*c[:,2]-q[:,2]*c[:,1])/den;h=(b[:,1]*q[:,2]-b[:,2]*q[:,1])/den
 ok=(k>=0)&(h>=0)&(k+h<=1)
 return (a[ok]+k[ok,None]*b[ok]+h[ok,None]*c[ok])[:,0]
for r in csv.DictReader((here/'initial-review.csv').open(encoding='utf-8-sig')):
 if not int(r['inside']):continue
 c=catalog('LoveRoom')[r['id']];p=UnityPy.load(str(stream/'LoveRoom'/c['file']));o=p.container[c['path']].read_typetree();s='LR'.index(r['side']);t=float(r['peak_ms'])/1000
 u=curves(o)[0](np.array([t]));a,b,w=arm(u,s);pts=np.r_[np.linspace(a[0],b[0],101)[30:],np.linspace(b[0],w[0],101)]
 pts=pts[(pts[:,1]>-.045)&(pts[:,1]<.147)]
 pt=pts[np.argmin(((pts[:,::2]/[.066,.039])**2).sum(1))]
 wall=sidewall(pt)
 assert len(wall)==2 and wall.min()<pt[0]<wall.max() and int(r['id'].split(':')[1]) in edges
 print(r['clip'],r['side'],t,(pt*1000).round(1),(sidewall(pt)*1000).round(1))
