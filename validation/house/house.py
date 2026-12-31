"""Kaede house, in metres. X right, Y towards rear, Z up. All surfaces authored here."""
import numpy as np, math, random, collections
from dataclasses import dataclass
from math import pi,sin,cos
from pathlib import Path
from contextlib import contextmanager
import trimesh
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parents[1]
A=R/'recreation/Recovered/Assets'
rgb={}
def swatch(spec):
    for pair in spec.split():
        k,v=pair.split(':')
        rgb[k]=bytes.fromhex(v)
swatch("""lime:f4ecd8 plaster:eadfc8 cream:fff3dc joint:c9bca9 sand:d2bf9d concrete:aea99e ash:8e908d stone:747a7d
ink:26303c iron:37434a slate:3d5060 lead:536475 flash:74838b black:1d2427 bronze:524239 smoke:665445
cedar:b5683d teak:995237 amber:cb824b honey:e89e5e bark:663e2d walnut:78452d end:58352c birch:ddac75 pine:e6bd8c
glass:5e8593 sky:93b2b7 lake:466779 tint:365162 shoji:ffe6ae lit:ffbf54 sun:fff19c snow:fff9e9
leaf:77933b fern:536e37 deep:365332 bud:9fbf50 olive:a5ae5f jade:397354 mint:63966a apple:b9cd6d
red:c73e26 vermilion:f25c29 copper:ab2d1b gold:f28c32 pink:f98c87 blossom:efb9c1
grass:91a958 moss:778d48 soil:645440 pebble:beb6a8 tile:c7beb1 path:dcd4c6 edge:616970
linen:e0d6bf sage:9baf94 sea:408584 denim:597881 aqua:79b0ab saffron:eeac39 plum:994753
mat:c7bd82 border:5a7863 blue:436178 rug:d38555 ivory:f5e8cd clay:ba5741""")
rnd=random.Random(35)
pick=rnd.choice
rf=rnd.uniform
data=collections.defaultdict(list)
pivots={}
# Rigid arrangements for the larger GearLab interior. These boundaries are
# metadata only, the standalone Kaede export retains the authored coordinates.
arrangements=collections.defaultdict(list)
fixtures=collections.defaultdict(list)
@dataclass(frozen=True)
class Fixture:
    span:slice
    name:str
    edge:str
    plane:float
    center:float=None
    height:float=None
    bracket:bool=False
    offset:tuple=(0,0,0)

@contextmanager
def fixture(name,edge,plane,**options):
    """Record a complete assembly for GearLab without changing the Kaede export.
    Edge names specify the contact face, e.g. x+ is the maximum X face.
    Wall planes and lateral centres use the unexpanded floor plan.
    """
    start=len(data[G])
    yield
    fixtures[G].append(Fixture(slice(start,len(data[G])),name,edge,plane,**options))
def arrangement(anchor=None):
    arrangements[G].append((len(data[G]),anchor))
def group(name,origin=(0,0,0)):
    global G
    G=name
    pivots[G]=np.array(origin,float)
def face(c,*v):
    data[G].append((c,v))
def block(c,p,u,v,w):
    p=np.array(p)
    a,b,d=p+u,p+v,p+w
    e,f,g,h=a+v,a+w,b+w,a+v+w
    face(c,p,b,e,a);face(c,d,f,h,g);face(c,p,a,f,d);face(c,b,g,h,e);face(c,p,d,g,b);face(c,a,e,h,f)
def box(c,x,y,z,X,Y,Z):
    assert X>x and Y>y and Z>z,(G,c,x,y,z,X,Y,Z)
    block(c,(x,y,z),(X-x,0,0),(0,Y-y,0),(0,0,Z-z))
def post(c,x,y,z,w,h,d=None):
    d=w if d==None else d
    box(c,x-w/2,y-d/2,z,x+w/2,y+d/2,z+h)
def unit(v):return v/np.linalg.norm(v)
def rod(c,a,b,r,s=None,N=8):
    a,b=np.array(a,float),np.array(b,float)
    w=unit(b-a)
    u=unit(np.cross(w,[0,0,1] if abs(w[2])<.8 else [1,0,0]))
    v=np.cross(w,u)
    ring=np.array([u*cos(i*2*pi/N)+v*sin(i*2*pi/N) for i in range(N)])
    P=a+ring*r; Q=b+ring*(r if s==None else s)
    for i in range(N):
        face(c,P[i-1],P[i],Q[i],Q[i-1])
        face(c,a,P[i],P[i-1]);face(c,b,Q[i-1],Q[i])
icos=[trimesh.creation.icosphere(subdivisions=j) for j in range(3)]
def clump(c,x,y,z,w,d,h,j=0,noise=.09):
    m=icos[1+j]
    points=m.vertices.view(np.ndarray)*np.array([rf(1-noise,1+noise) for _ in m.vertices])[:,None]*(w,d,h)+(x,y,z)
    for vs in points[m.faces]:face(c,*vs)
def pot(x,y,z,r,flower=False):
    rng=random.Random(x*541+y)
    for a,b,h,t,c in [(.69,.74,0,.09,'walnut'),(.74,1,.09,1.39,'clay'),(1,1.078,1.39,1.44,'teak'),(1.078,1.08,1.44,1.65,'cedar'),(1.08,1.03,1.65,1.69,'amber'),(.93,.93,1.69,1.70,'soil')]:
        rod(c,(x,y,z+r*h),(x,y,z+r*t),r*a,r*b,32)
    for i in range(14):
        a=i*2.4
        t=np.array((x+.9*r*cos(a),y+.9*r*sin(a),z+r*rng.uniform(2.42,3.40)))
        base=np.array((x,y,z+1.68*r))
        rod('jade',base,t,.036*r,.019*r,5)
        for j in range(3):
            p=base+(t-base)*(.11+.215*j)
            L=a+j*2.07
            q=p+np.array([cos(L),sin(L),.47])*r*(.68 if flower else 1.04)
            side=np.array([-sin(L),cos(L),.11])*r*.24
            mid=(q+p)*.5+[0,0,r*.26]
            face('fern',p,mid+side,q,mid-side)
            face('leaf',p,mid-side,q,mid+side)
        if flower:
            col=rng.choice(['pink','blossom','snow'])
            clump('saffron',*t,.097*r,.097*r,.106*r)
            for j in range(5):
                L=2*pi*j/5
                mid=t+np.array([cos(L),.65*sin(L),.84*sin(L)])*.175*r
                side=np.array([-sin(L),.65*cos(L),.84*cos(L)])*.136*r
                tip=mid+.75*(mid-t)+np.array([0,-.075*r,.05*r])
                face(col,t,mid-side,tip,mid+side)
                face(col,t,mid+side,tip,mid-side)
F=.45
U=3.35
# shell segment axis u along wall, v positive towards outside
def wall(name,start,side,length,z,top,windows,finish='plaster',planks=False):
    x,y=start
    a,b=side
    def rect(c,l,r,i,o,k,h):
        if r-l<.00001 or h-k<.00001:return
        xx=x+a*l+b*i; yy=y+b*l-a*i
        X=x+a*r+b*o; Y=y+b*r-a*o
        box(c,min(xx,X),min(yy,Y),k,max(xx,X),max(yy,Y),h)
    def solid(l,r,k,h):
        rect(finish,l,r,-.15,0,k,h)
        if h-k<.001:return
        # Flush warm inner finish, thin expressed siding joints on the street side.
        group(name+'/Cladding')
        if planks:
            for j in range(math.ceil(length/.135)):
                L=max(l,j*.135); H=min(r,j*.135+.127)
                rect(['cedar','amber','cedar','teak','cedar'][j%5],L,H,0,.026,k,h)
        else:
            for t in np.arange(z+.205,top,.21):
                if k+.005<t<h-.005:rect('joint',l,r,0,.005,t,t+.008)
        group(name+'/Walls')
    last=0
    for pos,w,base,height,style in sorted(windows):
        l=pos-w/2;r=pos+w/2;k=base+z;h=k+height
        assert l>=last and r<=length+.00001 and h<=top
        group(name+'/Walls')
        solid(last,l,z,top);solid(l,r,z,k);solid(l,r,h,top)
        last=r
        if style=='door':continue
        if style=='exit':group(name+'/TerraceSlider',(x+a*l,y+b*l,k))
        else:group(name+'/Windows')
        for j in [l,r]:rect('iron',j-.045,j+.045,-.145,.058,k-.04,h+.045)
        rect('iron',l,r,-.14,.055,h-.04,h+.045)
        rect('iron',l-.08,r+.08,-.14,.09,k-.035,k+.04)
        rect('flash',l-.08,r+.08,.09,.096,k+.016,k+.038)
        N=4 if w>2.15 else 2 if w>.82 else 1
        for j in range(N):
            p=l+j*w/N;q=p+w/N
            rect('black',p,p+.041,-.09,.021,k+.04,h-.04)
            rect('bronze',q-.025,q,-.09,.021,k+.04,h-.04)
            rect('window',p+.041,q-.025,-.041,-.024,k+.04,h-.04)
            # Fine glints on edge of sliding sash
            rect('flash',p+.032,p+.044,.021,.024,k+.04,h-.04)
            rect('glass',q-.043,q-.038,-.024,-.022,k+.07,h-.061)
            paper=name=='Ground' and ((x==1.05 and y<0) or (x==4.5 and y<0 and pos<2))
            rect('paper' if paper or style=='bath' else 'view',p+.04,q-.025,-.092,-.041,k+.04,h-.04)
            if paper:
                for t in range(1,7):rect('cedar',p,q,-.134,-.094,k+t*height/7,k+t*height/7+.017)
                for t in (.333,.667):rect('teak',p+(q-p)*t-.009,p+(q-p)*t+.009,-.131,-.094,k+.04,h-.04)
            if style=='screen':rect('iron',p,q,-.024,.01,k+.72,k+.756)
            if style=='bath':
                for t in np.arange(p+.085,q,.112):rect('iron',t,t+.015,.056,.08,k,h)
        if style=='awning':
            group(name+'/Cladding')
            rect('slate',l-.17,r+.17,.015,.40,h+.10,h+.17)
            rect('ink',l-.18,r+.18,.40,.43,h+.075,h+.17)
    group(name+'/Walls')
    solid(last,length,z,top)
def storey(name,z,top,upper):
    wall(name,(-4.5,0),(1,0),5.55,z,top,[(1.99,2.96,.025,2.16,'exit'),(4.52,.51,.37,1.79,'plain')] if upper else [(1.74,2.76,.10,2.08,'screen'),(4.1,1.20,0,2.10,'door')])
    wall(name,(1.05,-1.2),(1,0),3.45,z,top,[(1.725,2.37,.66,1.45,'awning')] if not upper else [(1.725,2.07,.71,1.42,'plain')],'walnut' if upper else 'lime',upper)
    wall(name,(1.05,0),(0,-1),1.2,z,top,[], 'walnut' if upper else 'lime',upper)
    wall(name,(4.5,-1.05),(0,1),8.1,z,top,[(1.78,1.43,.83,1.29,'awning'),(4.58,.51,1.06,1.04,'plain'),(6.84,1.34,1.28,.77,'bath' if not upper else 'plain')],'lime')
    wall(name,(4.5,7.2),(-1,0),9,z,top,[(1.49,1.57,1.18,.95,'bath'),(3.97,.82,.87,1.26,'plain'),(6.67,2.25,.88 if upper else 1.11,1.12,'awning')])
    wall(name,(-4.5,7.05),(0,-1),6.9,z,top,[(1.75,1.75,.84,1.26,'plain'),(5.13,1.81,.69,1.43,'awning')])
    group(name+'/Cladding')
    for x,y in [(-4.5,0),(1.05,-1.2),(4.5,-1.2),(4.5,7.2),(-4.5,7.2)]:
        post('smoke',x,y,z,.084,top-z)
    for x,y in [(-4.59,.24),(4.59,-.91),(4.59,6.95),(-4.59,6.95)]:
        rod('iron',(x,y,z-.21),(x,y,top),.048)
        for t in [.34,2.34]:post('flash',x,y,z+t,.109,.034)
group('Ground/Floor')
box('concrete',-4.5,0,.01,4.5,7.2,.29)
box('concrete',1.05,-1.2,.01,4.5,0,.45)
box('pine',-4.5,0,.29,-1.28,1.45,F)
box('pine',.44,0,.29,4.5,1.45,F)
box('pine',-4.5,1.45,.29,4.5,7.2,F)
box('tile',-1.28,0,.29,.44,1.45,.306)
box('cedar',-1.28,1.432,.304,.44,1.45,F+.005)
box('pine',1.2,-1.05,F,4.35,.01,F+.012)
group('Upper/Floor')
for l,r,i,o in [(-4.5,4.5,0,2.65),(-4.5,0,2.65,7.2),(1.12,4.5,2.65,7.2),(0,1.12,6,7.2),(1.05,4.5,-1.2,0)]:
    box('cream',l,i,3.14,r,o,3.32);box('birch',l,i,3.32,r,o,U)
storey('Ground',F,3.14,False)
storey('Upper',U,6.04,True)
group('Ground/EntryDoor',(-1,0,.306))
box('teak',-1,-.023,.306,-.045,.06,2.55)
for j in range(9):
    x=-.995+j*.105
    box(['cedar','amber','cedar'][j%3],x,-.05,.32,x+.099,-.023,2.535)
for x in [-.82,-.74]:box('shoji',x,-.056,.52,x+.038,-.05,2.36)
for y in [-.112,.119]:
    post('black',-.17,y,.98,.038,.84)
    for z in (1.06,1.74):box('iron',-.19,min(y,0),z,-.15,max(0,y),z+.038)
group('Ground/Portal')
for x in [-1.05,-.02,.2]:post('bronze',x,0,.304,.066,2.312,.225)
box('bronze',-1.09,-.11,2.55,.25,.11,2.63)
box('shoji',.012,-.035,.31,.169,.002,2.54)
for z in np.arange(.38,2.54,.19):box('teak',0,-.053,z,.18,-.03,z+.022)
box('black',.40,-.103,1.77,.58,-.01,2.18)
box('lit',.415,-.133,1.816,.565,-.103,2.136)
for z in (1.788,2.133):box('iron',.39,-.161,z,.59,-.086,z+.035)
group('Ground/EntrySteps')
box('stone',-1.54,-1.85,.01,.85,0,.155)
box('ash',-1.54,-1.52,.155,.85,0,.30)
for i in range(6):
    for j in range(4):box('tile',-1.54+i*.398,-1.52+j*.38,.30,-1.148+i*.398,-1.146+j*.38,.306)
# Vertical entry screen, exposed balcony beams
group('Ground/Porch')
for j in range(6):post('cedar',.80,-1.254+j*.185,.30,.084,2.83,.108)
for x in [-4.28,-1.48,.76]:
    post('walnut',x,-1.26,.015,.145,3.125)
    post('stone',x,-1.26,.01,.19,.34)
box('teak',-4.48,-1.38,2.965,.89,-1.18,3.14)
group('Ground/Engawa')
for i in range(8):box(['cedar','teak','cedar'][i%3],-4.34,-1.17+i*.145,.374,-1.57,-1.037+i*.145,.432)
for x in [-4.24,-2.97,-1.71]:post('walnut',x,-.97,.02,.117,.354)
box('walnut',-4.34,-1.14,.29,-1.57,-1.04,.375)
box('teak',-3.59,-1.50,.055,-2.37,-1.17,.216)
group('Upper/Balcony')
box('cream',-4.55,-1.465,3.13,.935,.0,U)
box('slate',-4.59,-1.51,3.268,.97,-1.46,U)
box('plaster',-4.55,-1.46,U,.93,-1.32,3.66)
for x in [-4.51,.885]:
    box('plaster',x-.05,-1.32,U,x+.05,0,3.66)
    box('iron',x-.054,-1.44,4.39,x+.054,0,4.46)
    for i in range(10):post('walnut',x,-1.29+i*.133,3.66,.05,.73)
for i in range(41):post('cedar' if i%10 else 'iron',-4.495+i*.134,-1.396,3.66,.068,.734,.073)
for z in [3.655,4.337]:box('iron',-4.57,-1.46,z,.942,-1.33,z+.055)
box('walnut',-4.58,-1.48,4.39,.958,-1.309,4.462)
for x in [-4.065,-3.66,.32]:pot(x,-.937,U,.163,True)

# Cross gable. Trim the front standing seams at the intersection.
group('Roof/Ceiling')
box('cream',-4.51,-.01,6.04,4.51,7.21,6.118)
box('cream',1.045,-1.205,6.04,4.51,-.01,6.118)
group('Roof/Gables')
for x in [-4.5,4.35]:
    a=(x,0,6.118);b=(x,7.2,6.118);c=(x,3.6,7.49)
    face('lime',a,c,b);face('lime',*(np.array([a,b,c])+(.15,0,0)))
    for i in range(4):
        y=3.12+i*.25
        post('ink',x+(-.01 if x<0 else .16),y,6.47,.042,.48,.087)
for y in [-1.202,-1.05]:
    a=(1.05,y,6.118);b=(4.5,y,6.118);c=(2.775,y,7.22)
    if y<-1.1:face('teak',a,b,c)
    else:face('teak',a,c,b)
for i in range(26):
    x=1.05+i*.135
    box(['cedar','amber','cedar','teak','cedar'][i%5],x,-1.226,6.04,min(x+.127,4.5),-1.203,7.243-abs(x-2.775)*.634)
for j in range(6):box('bronze',2.44,-1.272,6.34+j*.06,3.11,-1.224,6.373+j*.06)
group('Roof/StandingSeams')
# roof plane undersides, edges and raised ribs
for sign in [1,-1]:
    y=-.62 if sign==1 else 7.82
    slope=1.68/4.22
    def main(c,l,r,t,b,h):
        y0=y+sign*t
        if sign==1:block(c,(l,y0,6.032+t*slope+b),(r-l,0,0),(0,3.6-y0,(4.22-t)*slope),(0,0,h))
        else:block(c,(l,3.6,7.712+b),(r-l,0,0),(0,y0-3.6,-(4.22-t)*slope),(0,0,h))
    main('walnut',-5.02,5.02,0,-.13,.135)
    main('slate',-5.048,5.048,0,.005,.087)
    for x in (-5.064,5.014):main('ink',x,x+.05,0,-.165,.284)
    for x in np.arange(-4.94,4.98,.348):
        t=max(0,(1.365-.615*abs(x-2.775))/slope) if sign==1 else 0
        main('lead',x,x+.031,t,.09,.042)
    box('ink',-5.064,y-.066,5.86,5.064,y+.064,6.136)
    box('lead',-5.07,y-.077,6.075,5.07,y+.077,6.132)
    for x in [-4.59,4.59]:
        rod('iron',(x,y,5.96),(x,.24 if sign==1 and x<0 else -.91 if sign==1 else 6.95,5.79),.052)
box('ink',-5.093,3.474,7.74,5.093,3.726,7.883)
for sign in (1,-1):
    x=2.775-2.22*sign
    def front(c,l,r,t,b,h):
        p=x+sign*t
        if sign==1:block(c,(p,l,6.032+t*.615+b),(2.775-p,0,(2.22-t)*.615),(0,r-l,0),(0,0,h))
        else:block(c,(2.775,l,7.3973+b),(p-2.775,0,-(2.22-t)*.615),(0,r-l,0),(0,0,h))
    front('teak',-1.819,2.73,0,-.139,.145)
    front('slate',-1.86,2.79,0,.006,.09)
    front('ink',-1.9,-1.813,0,-.174,.304)
    front('flash',-1.918,-1.9,0,.072,.057)
    for y in np.arange(-1.733,2.72,.355):
        front('lead',y,y+.031,max(0,(y+.62)*slope/.615),.095,.038)
    box('iron',x-.044,-1.92,5.878,x+.044,-.62,6.164)
    rod('ink',(x,-.62,6.151),(2.775,2.81,7.516),.062,N=6)
box('iron',2.67,-1.941,7.402,2.88,2.97,7.558)
# floor thresholds, wall belts
for name,z in [('Ground',.429),('Upper',3.237)]:
    group(name+'/Trim')
    for x in [-4.514,4.51]:box('smoke',x-.014,.02 if x<0 else -1.19,z,x+.014,7.2,z+.086)
    box('smoke',1.03,-1.235,z,4.537,-1.2,z+.087)
    box('smoke',-4.52,7.2,z,4.517,7.228,z+.085)
    if name=='Ground':
        for x,X in [(-4.51,-1.001),(.209,1.05)]:
            box('plaster',x,0,.29,X,.148,.45)
            box('smoke',x,-.029,z,X,0,z+.092)
# AC condenser, pipes
group('Ground/Service')
for x in (4.84,):
    for y in (3.54,4.16):post('stone',x,y,.02,.116,.177,.142)
    box('linen',4.68,3.36,.182,5.01,4.38,.91)
    rod('iron',(5.01,3.715,.551),(5.028,3.715,.551),.286,N=24)
    for k in range(11):
        z=.31+k*.048
        box('tile',5.029,3.42,z,5.045,4.01,z+.018)
    box('blue',5.01,4.12,.727,5.03,4.31,.781)
    rod('ivory',(4.564,4.26,.41),(4.564,4.26,2.68),.04)
    rod('ivory',(4.564,4.26,2.68),(4.49,4.26,2.68),.04)

def partition(name,x1,y1,x2,y2,z,doors):
    group(name+'/Rooms')
    hor=y1==y2
    def part(c,l,r,b,t,w):
        if r<=l:return
        if hor:box(c,l,y1-w,b,r,y1+w,t)
        else:box(c,x1-w,l,b,x1+w,r,t)
    last=x1 if hor else y1
    for l,r in doors+[(x2 if hor else y2,None)]:
        part('ivory',last,l,z,z+2.69,.061)
        part('teak',last,l,z,z+.095,.069)
        if r is None:break
        for t in [l,r]:part('walnut',t-.042,t+.042,z,z+2.08,.084)
        part('walnut',l,r,z+2.048,z+2.13,.084)
        part('ivory',l,r,z+2.13,z+2.69,.061)
        last=r
partition('Ground',-1.28,.15,-1.28,3.85,F,[(2.567,3.81)])
partition('Ground',1.115,.15,1.115,7.05,F,[(.37,1.66),(6.034,7.043)])
partition('Ground',1.14,3.52,4.35,3.52,F,[])
partition('Ground',1.14,5.44,4.35,5.44,F,[(2.23,3.23)])
partition('Upper',-1.04,.15,-1.04,7.05,U,[(2.11,3.14),(4.29,5.37)])
partition('Upper',-4.35,3.68,-1.04,3.68,U,[])
partition('Upper',1.116,.15,1.116,7.05,U,[(.65,1.79),(6.04,7.04)])
partition('Upper',1.14,3.94,4.35,3.94,U,[])
group('Ground/Stairs')
for j in range(16):
    y=2+j*.25
    t=F+(j+1)*2.9/16
    box('teak',0,y,F,1.046,y+.25,t-.036)
    box('birch',-.012,y-.023,t-.036,1.05,y+.25,t)
for j in range(0,17,2):
    y=2+j*.25
    post('bronze',-.02,y,F+j*2.9/16,.052,1.005)
rod('walnut',(-.02,2,F+1.0),(-.02,6,U+1.0),.043)
group('Upper/StairGuard')
for j in range(12):post('bronze',-.048,2.698+j*.295,U,.04,.978)
box('walnut',-.08,2.655,U+.975,-.015,6.0,U+1.035)
group('Ground/Interior')
def table(x,y,z,w,d,h,c='cedar'):
    for a in [-1,1]:
        for b in [-1,1]:post('walnut',x+a*(w/2-.072),y+b*(d/2-.072),z,.058,h-.05)
    box(c,x-w/2,y-d/2,z+h-.05,x+w/2,y+d/2,z+h)
def cabinet(x,y,z,w,d,h):
    box('cedar',x,y,z,x+w,y+d,z+h)
    box('birch',x-.013,y-.016,z+h,x+w+.013,y+d+.01,z+h+.042)
    for j in range(3):
        k=z+j*h/3
        box('amber',x+.016,y-.025,k+.016,x+w-.016,y,k+h/3-.016)
        post('bronze',x+w/2,y-.048,k+h/6,.101,.026,.055)
def rug(x,y,z,w,d,c='denim'):
    box(c,x,y,z,x+w,y+d,z+.014)
    for i in (0,.059):
        for j in (i+.055,d-.079-i):box('ivory',x+.04,y+j,z+.014,x+w-.04,y+j+.024,z+.017)
arrangement('entry')
# Shoe storage, seating, kitchen and wash area
box('cedar',-1.211,.334,.306,-.906,1.361,1.31)
box('birch',-1.213,.312,1.31,-.879,1.383,1.352)
for y in [.346,.853]:
    box('amber',-.907,y,.348,-.891,y+.492,1.286)
    post('bronze',-.866,y+.243,.981,.033,.138)
pot(-1.045,.86,1.352,.112,True)
arrangement()
rug(-4.11,.65,F,2.51,2.88)
arrangement('coffee')
box('clay',-3.13,1.58,.844,-2.91,1.89,.877)
box('ivory',-3.11,1.59,.878,-2.895,1.87,.899)
arrangement('tv')
box('walnut',-4.29,1.06,F,-3.94,2.87,.83)
with fixture('TV','z-',.83):
    box('black',-4.21,1.22,.857,-4.12,2.71,1.73)
    box('tint',-4.121,1.25,.894,-4.108,2.68,1.701)
arrangement('plant')
pot(-3.92,.48,F,.246)
for x in [-3.01,-2.05]:
    for s in [-1,1]:
        y=4.56+s*.69
arrangement('dining')
pot(-2.53,4.56,1.20,.09,True)
arrangement('kitchen')
cabinet(-4.28,6.38,F,2.73,.62,.841)
box('flash',-3.95,6.44,1.33,-3.17,6.903,1.362)
box('tint',-3.88,6.487,1.362,-3.24,6.85,1.369)
arrangement()
# tatami, low tea table, four zabuton
for i in range(2):
    for j in range(4):
        x=1.212+i*1.55;y=-1.026+j*1.116
        box('border',x,y,F+.013,x+1.55,y+1.116,F+.05)
        box('mat',x+.046,y+.004,F+.05,x+1.507,y+1.107,F+.062)
arrangement('tea')
table(2.77,1.31,F+.062,1.19,.78,.349,'walnut')
arrangement('flowers')
pot(3.98,-.693,F+.062,.202,True)
def bath(y,z):
    arrangement()
    box('tile',1.23,y,z,4.315,6.995,z+.025)
    arrangement("tub" if z==F else "upperTub")
    t=3.72 if z==F else 5.861
    box('snow',2.528,t,z+.026,4.24,t+1.055,z+.591)
    box('aqua',2.659,t+.115,z+.591,4.116,t+.921,z+.6)
    arrangement("basin" if z==F else "upperBasin")
    v=6.29 if z==F else 4.386
    cabinet(3.325,v,z+.025,.924,.564,.81)
    rod('snow',(3.775,v+.211,z+.876),(3.775,v+.211,z+1.011),.148,.19,32)
    rod('linen',(3.775,v+.211,z+1.011),(3.775,v+.211,z+1.013),.16,.165,32)
    # A freestanding vanity mirror seats on the back edge of its own counter.
    with fixture('vanity mirror','z-',z+.877,offset=(0,-.075,0)):
        box('walnut',3.35,v+.617,z+.82,4.22,v+.645,z+1.902)
        box('sky',3.377,v+.58,z+1.016,4.192,v+.617,z+1.866)
    u=4.127 if z==F else 4.634
bath(3.596,F)
group('Upper/Interior')
bath(4.015,U)
def bed(x,y,w,c):
    box('walnut',x,y,U,x+w,y+2.035,U+.282)
    box('teak',x,y+2.035,U,x+w,y+2.115,U+.916)
arrangement('main')
bed(-3.868,1.273,1.824,'denim')
cabinet(-1.89,3.002,U,.58,.424,.53)
arrangement('kids')
bed(-3.999,4.81,1.069,'sage')
arrangement('study')
bed(2.902,1.492,1.119,'rug')
for x,y in [(-2.13,6.47),(2.53,-.626)]:
    arrangement("writing" if y<0 else "homework")
    table(x,y,U,1.43,.656,.748)
    table(x,y+(.682 if y<0 else -.682),U,.477,.454,.42,'aqua')
    pot(x+.532,y,U+.748,.086)
arrangement('shelf')
cabinet(1.262,3.17,U,1.246,.545,1.83)
arrangement()
rug(1.518,-.141,U,1.23,2.84,'sage')
rug(-2.81,4.101,U,1.411,1.903,'rug')

group('Garden/Site')
box('stone',-6.14,-4.72,-.281,6.14,8.43,-.07)
box('grass',-6.11,-4.69,-.07,6.11,8.4,.009)
box('pebble',4.68,-3.935,.01,5.895,8.15,.024)
box('pebble',-5.85,7.3,.009,4.68,8.179,.023)
for i in range(5):
    y=-4.707+i*.572
    for j in range(3):
        x=-1.493+j*.72
        box(pick(['tile','path','path']),x,y,.009,x+.703,y+.552,.045)
for i in range(7):
    rod('tile',(1.1+i*.592,-2.27-.36*sin(i),.01),(1.1+i*.592,-2.27-.36*sin(i),.057),rf(.243,.300),N=7)
for x in [-6.006,6.006]:
    post('concrete',x,1.853,.01,.196,.56,13.077)
    for j in range(12):post('iron',x,-4.46+1.15*j,.55,.069,.70)
    for i in range(4):post('smoke',x,1.863,.624+i*.153,.089,.105,13.014)
box('concrete',-6.09,8.19,.01,6.09,8.37,1.33)
for x,X in [(-6.104,-1.728),(.905,6.104)]:
    box('ash',x,-4.682,.012,X,-4.452,.63)
    for j in range(3):
        for i in np.arange(x,X-.01,.492):box(pick(['tile','pebble','tile']),i,-4.705,.027+j*.20,min(i+.485,X),-4.68,.219+j*.2)
    box('stone',x,-4.718,.628,X,-4.428,.695)
    for i in np.linspace(x+.064,X-.064,5):post('iron',i,-4.579,.695,.064,.59)
    for j in range(4):box('bronze',x,-4.628,.749+j*.139,X,-4.542,.839+j*.139)
# masonry gatepost, parcel box, intercom
group('Garden/Gate')
box('plaster',.767,-4.7,.008,1.79,-4.307,1.635)
box('iron',.737,-4.726,1.636,1.82,-4.294,1.696)
box('iron',.922,-4.77,.843,1.618,-4.62,1.113)
box('red',.933,-4.804,.863,1.606,-4.77,1.076)
box('black',1.015,-4.815,1.001,1.53,-4.801,1.042)
box('bronze',.94,-4.726,1.282,1.333,-4.70,1.426)
box('iron',1.444,-4.759,1.266,1.581,-4.70,1.491)
rod('sky',(1.514,-4.759,1.429),(1.514,-4.772,1.429),.033)
rod('snow',(1.514,-4.759,1.318),(1.514,-4.779,1.318),.021)
for i in range(7):post('teak',-1.769-.109*i,-4.425,.012,.069,1.49)
# Dedicated late-spring foliage. Swatches encode the light wrap of a cluster.
swatch("""window:7092b6 slate:394761 lead:53637c plaster:f2e9dc cedar:b66b49 teak:905135
grass:88ad63 lime:fff5e4 leaf:82aa4c fern:568150 bud:9fc755 iron:364053 ink:222937""")
for kind,colors in enumerate([
    '973f61 b65977 cb7791 d989a1 ea9caf f8b6c5 ffc7d3 ffd6db ffe3e2 fff1ed',
    '214442 2a5853 356954 438554 579d51 77ae54 97c44f b2d764 d7e681 e6f7ad',
    '234546 31584c 416c47 528249 73a148 95b949 a9c657 c3d769 d6ea8d e2f5a9',
    '345852 436954 4f8158 609567 74a771 8fb76d aaca77 bbd97a d2eb92 eaf9ab']):
    for i,col in enumerate(colors.split()):rgb[f'bot{kind}_{i}']=bytes.fromhex(col)
garden_rng=np.random.default_rng(151)
simple_clump=clump
def clump(c,x,y,z,w,d,h,j=0,noise=.09):
    if w<.12:
        simple_clump(c,x,y,z,w,d,h,0,.03)
        return
    petal=c in ['copper','red','vermilion','gold']
    shrub=z<1.1
    kind=0 if petal else (2 if c in ('bud','leaf','olive','deep') else 3) if shrub else 1
    bias={'copper':-1,'red':0,'vermilion':.65,'gold':1.36,'deep':-2,'fern':-1,'bud':1}.get(c,0)
    g=garden_rng
    count=int(48+74*w*d)
    def normals(a):return a/np.linalg.norm(a,axis=1)[:,None]
    o=np.array([x,y,z])
    scale=np.array([w,d,h])
    def tone(t):return f'bot{kind}_{max(0,min(9,int(t+bias)))}'
    # Rounded shaded core, fragmented by overlapping sprays around its silhouette.
    m=icos[1]
    points=o+m.vertices.view(np.ndarray)*scale*.745
    for vs in points[m.faces]:
        face(tone(2.15+2.85*(vs[0,2]-z)/h),*vs)
    axis=normals(g.normal(size=(count,3)))
    centers=o+axis*scale*g.uniform(.69,1.08,(count,1))
    normal=normals(axis+g.normal(size=axis.shape)*.47+(0,0,.38))
    along=normals(np.cross(normal,g.normal(size=axis.shape)))
    cross=np.cross(normal,along)
    widths=g.uniform(.157,.345,count)*min(.515,max(w,d,h))
    tones=4.37+axis[:,2]*2.52+g.normal(size=count)*1.02
    for p,a,b,r,t in zip(centers,along,cross,widths,tones):
        # Crown lobes are drawn as sprays, each one unique in scale and orientation.
        if petal:
            a=a*r;b=b*r
            face(tone(t),p-a,p-.36*a-b*.82,p+.82*a-b*.44,p+b*.59)
            face(tone(t+.56),p-b*.35,p+a*.82-b*.44,p+a*.63+b*.7,p-.26*a+b)
            if t>4:
                q=p+b*.76
                face(tone(t+1.71),q-a*.47,q-b*.24,q+a*.26,q+b*.36)
        else:
            a=a*r*1.32;b=b*r*.58
            face(tone(t),p-a,p-.24*a-b,p+a,p+.07*a+b)
            q=p-.44*a
            face(tone(t+.74),q-b*1.82,q-b*.59+a*.47,q+b*.62,q-.32*a-b*.39)
# Decorative straps on the posts, exposed rafter tails, small details around the porch.
group('Ground/Portal')
for x in [-4.28,-1.48,.76]:
    for z in [.343,2.83]:post('iron',x,-1.26,z,.154,.088)
    for z in [.384,2.876]:rod('flash',(x,-1.34,z),(x,-1.35,z),.019)
for i in range(14):
    x=-4.21+i*.376
    box('walnut',x,-1.403,3.029,x+.073,-.033,3.127)
box('walnut',.383,-.043,1.282,.609,-.019,1.59)
box('iron',.402,-.057,1.312,.59,-.044,1.56)
rod('sky',(.495,-.057,1.481),(.495,-.067,1.481),.04,N=16)
rod('lit',(.495,-.057,1.363),(.495,-.066,1.363),.017,N=12)
group('Upper/Cladding')
for i in range(22):
    x=-4.478+i*.42
    if x<.59:box('walnut',x,-.58,5.826,x+.063,.003,5.987)
    box('walnut',x,7.2,5.826,x+.063,7.78,5.986)
group('Garden/Gate')
for x,z,s in [(1.137,1.368,.052),(1.084,1.307,.044),(1.19,1.307,.044)]:
    for (l,b),(r,t) in [((0,-.48),(0,.6)),((-.59,.23),(.59,.23)),((0,.21),(-.61,-.35)),((0,.21),(.61,-.35))]:
        rod('ivory',(x+l*s,-4.731,z+b*s),(x+r*s,-4.731,z+t*s),.004,N=6)
group('Garden/Planting')
for a in [-4.923,-1.316,.413]:pot(a,-1.667,.016 if a<-2 else .156,.208,True)
pot(1.35,-1.658,.015,.296)
pot(1.88,-1.57,.01,.165,True)
for x,y,r in [(-4.9,-2.084,.754),(-3.07,-3.14,.55),(3.73,-3.513,.808),(4.83,-2.75,.69),(-5.2,2.18,.476),(5.35,6.97,.502)]:
    clump('deep',x,y,.48*r,r*1.34,r,.60*r,1)
    for j in range(13):
        a=2.4*j
        clump(pick(['leaf','fern','bud','olive','jade']),x+r*sin(a),y+.74*r*cos(a),rf(.36,.85)*r,r*rf(.37,.678),r*.55,r*.59,1)
for j in range(54):
    x=pick([rf(-5.54,-2.09),rf(2.18,5.48)])
    y=rf(-4.193,-3.213)
    clump(pick(['mint','fern','leaf','olive','bud']),x,y,.165,.29,.264,.343)
    for i in range(4):clump(pick(['blossom','pink','snow','saffron']),x+rf(-.223,.223),y+rf(-.177,.177),rf(.353,.52),.074,.063,.057)
def tree(x,y,s,autumn):
    palette=['copper','red','vermilion','gold'] if autumn else ['deep','fern','leaf','bud']
    def pt(dx,dy,z):return np.array([x+dx*s,y+dy*s,z*s])
    stem=pt(-.142,.043,1.47)
    rod('end',pt(0,0,0),stem,.134*s,.085*s)
    for j in range(8):
        a=j*2.4
        t=rf(.75,1.26)*(1-j*.092)
        b=pt(t*.64*cos(a),t*.64*sin(a),1.798+.226*j)
        rod('bark',stem,b,.069*s,.039*s,6)
        for i in range(3):
            dx=t*1.23*cos(a)+rf(-.37,.37);dy=t*1.18*sin(a)+rf(-.39,.39)
            if y>0:
                dx=min(dx,.41) if x<0 else max(dx,-.41)
            h=2.32+.253*j+rf(-.135,.137)
            end=pt(dx,dy,h)
            rod('bark',b,end,.038*s,.017*s,5)
            for k in range(6):
                u=rf(-.365,.365);v=rf(-.369,.369)
                c=pick(palette[1:] if k>2 else palette[:3])
                clump(c,*pt(dx+u,dy+v,h+.076*k),s*rf(.31,.612),s*rf(.286,.549),s*rf(.224,.46),0,.24)
tree(-4.758,-3.024,.974,True)
tree(5.013,-2.975,.749,False)
tree(-5.54,5.31,.813,False)
tree(5.55,7.39,.807,True)
for i in range(132):
    x=pick([rf(-5.85,-1.61),rf(.772,5.78)])
    y=rf(-4.27,-1.89)
    for j in range(3):
        a=rf(0,6.28)
        p=(x+.053*cos(a),y+.053*sin(a),.01)
        q=(x-.053*cos(a),y-.053*sin(a),.01)
        t=(x+rf(-.09,.09),y+rf(-.09,.09),rf(.074,.212))
        c=pick(['moss','bud','apple'])
        face(c,p,q,t);face(c,q,p,t)

if __name__=='house':
    import interiors
    with np.load(D/'furniture.npz') as pack:
        furniture={k[:-2]:(pack[k],pack[k[:-2]+'-I']) for k in pack.files if k.endswith('-V')}
