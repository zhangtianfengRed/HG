"""Author Japanese pocket doors directly into the furnished GearLab prefab."""
import numpy as np
import math,re
from assets import A,G,save,ref,node,obj,renderer,guid
from surface import swatches,SIZE
from space import factor

# Label, finish, along X, centre of wall, raw jambs, deck, pocket direction.
def portals():
    for name,style,cross,wall,a,b,floor,side in [
        ('客厅','Koshi',False,-1.28,2.567,3.81,.45,-1),
        ('和室','Shoji',False,1.115,.37,1.66,.45,1),
        ('洗衣间','Reed',False,1.115,6.034,7.043,.45,-1),
        ('一楼浴室','Reed',True,5.44,2.23,3.23,.45,-1),
        ('主卧','Fuji',False,-1.04,2.11,3.14,3.35,-1),
        ('次卧','Fuji',False,-1.04,4.29,5.37,3.35,1),
        ('书房','Koshi',False,1.116,.65,1.79,3.35,1),
        ('二楼浴室','Reed',False,1.116,6.04,7.04,3.35,-1)]:
        center=(a+b)*.5*factor
        yield name,style,cross,(center,floor,wall*factor) if cross else (wall*factor,floor,center),(b-a-.084)*factor,side
    yield '餐厨','Koshi',False,(-1.015,.45,6.96),1.56,1

def vec(v):return '{x: %.8g, y: %.8g, z: %.8g}'%tuple(v)

class Model:
    def __init__(self):self.v=[];self.i=[]
    def polygon(self,c,points,normal):
        p=np.array(points)
        if np.cross(p[1]-p[0],p[2]-p[0])@normal<0:p=p[::-1]
        u,v=swatches[c]/SIZE
        k=len(self.v)
        self.v.extend([(*x,*normal,u,1-v) for x in p])
        for j in range(1,len(p)-1):self.i.extend((k,k+j,k+j+1))
    def box(self,c,x,y,z,X,Y,Z):
        assert x<X and y<Y and z<Z,(x,y,z,X,Y,Z)
        for d in (0,1,2):
            for sign in (-1,1):
                n=[0,0,0];n[d]=sign
                p=[]
                for l,h in [(0,0),(1,0),(1,1),(0,1)]:
                    q=[x,y,z]
                    if sign>0:q[d]=[X,Y,Z][d]
                    if l:q[(d+1)%3]=[X,Y,Z][(d+1)%3]
                    if h:q[(d+2)%3]=[X,Y,Z][(d+2)%3]
                    p.append(q)
                self.polygon(c,p,n)
    def ornament(self,c,xy,z):
        for side in (-1,1):
            self.polygon(c,[(x,y,side*z) for x,y in xy],(0,0,side))
    def disk(self,c,x,y,z,r):
        self.ornament(c,[(x+r*math.cos(a),y+r*math.sin(a)) for a in np.arange(32)*math.pi/16],z)
    def write(self,name):
        path=G/'DoorMeshes'/(name+'.asset')
        raw=(A/'KaedeHouse/Meshes/Ground_Floor.asset').read_text()
        v=np.asarray(self.v,'<f4');i=np.asarray(self.i,'<u2')
        assert i.max()<len(v)<65536 and 'm_IndexFormat: 0' in raw
        a,b=v[:,:3].min(0),v[:,:3].max(0)
        for key,value in [('m_Name',name),('m_Center',vec((a+b)/2)),('m_Extent',vec((b-a)/2)),
            ('vertexCount',len(v)),('m_VertexCount',len(v)),('indexCount',len(i)),
            ('m_IndexBuffer',i.tobytes().hex()),('m_DataSize',v.nbytes),('_typelessdata',v.tobytes().hex())]:
            raw,num=re.subn(r'(?m)^(\s*'+key+r': ).*',lambda m:m[1]+str(value),raw)
            assert num,(key,name)
        save(path,raw,4300000)
        return ref(path,4300000)

def landscape(m,h,side):
    # Continuous ridges across both fusuma panels, with a gold sun and swifts.
    if side>0:m.disk('amber',h*.18,1.37,.008,.139)
    for layer,c in enumerate(['pillow','sky','sage','tint','denim']):
        def hill(x):
            t=x/h+side
            return 1.16-.193*layer+.092*math.sin(3.41*t+layer*1.66)+.021*math.sin(11*t+layer)+.007*math.cos(23*t+layer)
        points=np.linspace(-h+.04,h-.04,39)
        for x,X in zip(points,points[1:]):
            m.ornament(c,[(x,.117),(X,.117),(X,hill(X)),(x,hill(x))],.009+.0015*layer)
    if side<0:
        for x,y,r in [(.066,1.47,.062),(-.074,1.58,.047),(-.135,1.39,.038)]:
            for k in (-1,1):
                m.ornament('ink',[(x,y),(x+k*r,y+.46*r),(x+k*.32*r,y+.33*r)],.009)

def panel(width,style,side):
    h=width/2;m=Model()
    base={'Fuji':'cream','Shoji':'ivory','Koshi':'creamcloth','Reed':'sky'}[style]
    m.box(base,-h+.025,.075,-.006,h-.025,1.996,.006)
    # Rails, timber edge banding and shadow reveals are visible from either room.
    for sign in (-1,1):
        x=sign*(h-.023)
        m.box('walnut',x-.023,.016,-.020,x+.023,2.034,.020)
        m.box('cedar',x-.014,.029,-.021,x+.014,2.025,.021)
    for y,H in [(.016,.13),(1.977,2.034)]:
        m.box('walnut',-h+.046,y,-.02,h-.046,H,.02)
        m.box('teak',-h+.047,y+.012,-.021,h-.047,H-.012,.021)
    if style=='Fuji':
        landscape(m,h,side)
    else:
        baseH=.385 if style!='Reed' else .27
        m.box('teak',-h+.046,.13,-.013,h-.046,baseH,.013)
        for i in range(3):
            y=.142+i*(baseH-.139)/3
            m.box('cedar',-h+.057,y,-.014,h-.057,y+(baseH-.160)/3,.014)
        n={'Koshi':6,'Shoji':4,'Reed':9}[style]
        for x in np.linspace(-h+.042,h-.042,n+1)[1:-1]:
            m.box('teak',x-.008,baseH,-.012,x+.008,1.977,.012)
        heights={'Shoji':np.linspace(baseH,1.977,9)[:-1],
                 'Koshi':[baseH,.537,1.66,1.81],'Reed':[baseH,.89,1.02,1.78]}[style]
        for j,y in enumerate(heights):
            m.box('walnut' if not j else 'teak',-h+.046,y,-.016,h-.046,y+(.036 if not j else .019),.016)
    x=side*(h-.075)
    m.box('walnut',x-.042,.848,-.018,x+.042,1.06,.018)
    for c,r,z in [('honey',.035,.019),('bronze',.029,.020),('ink',.022,.021)]:
        m.disk(c,x,.954,z,r)
    return m

def frame(width,kitchen):
    m=Model();h=width*.5
    m.box('walnut',-h,.001,-.077,h,.011,.077)
    m.box('walnut',-h,2.036,-.093,h,2.048,.093)
    for z in (-.027,.027):
        m.box('honey',-h,.011,z-.005,h,.014,z+.005)
        m.box('bronze',-h,2.024,z-.006,h,2.036,z+.006)
    for y in (2.062,2.106):
        m.box('cedar',-h-.08,y,-.12,h+.08,y+.009,.12)
    if kitchen:
        # Door local X points to the rear of the house, local Z towards the kitchen.
        for x,X in [(-1.57,-h-.024),(h+.024,2.91)]:
            m.box('plaster',x,0,-.085,X,2.69,.085)
            m.box('teak',x,.002,-.096,X,.096,.096)
        m.box('plaster',-1.654,0,.085,-1.49,2.69,.78)
        m.box('teak',-1.668,.001,.085,-1.478,.098,.78)
        for x in (-h-.058,h+.058):m.box('walnut',x-.058,0,-.118,x+.058,2.08,.118)
        m.box('walnut',-h,2.048,-.118,h,2.13,.118)
        m.box('plaster',-h,2.13,-.085,h,2.69,.085)
    return m

def physics(s,n,mesh=None,width=0):
    kind='MeshCollider' if mesh else 'BoxCollider'
    s+=node(n+4,'Door collision',n,[],[n+6],layer=2)
    s+=obj(64 if mesh else 65,n+6,kind,n+4).replace('MeshCollider:\n','MeshCollider:\n  serializedVersion: 5\n')
    s+='''  m_Material: {fileID: 0}
  m_IncludeLayers:
    serializedVersion: 2
    m_Bits: 64
  m_ExcludeLayers:
    serializedVersion: 2
    m_Bits: 4294967231
  m_LayerOverridePriority: 100
  m_IsTrigger: 0
  m_Enabled: 1
'''
    if mesh:return s+'  m_Convex: 0\n  m_CookingOptions: 30\n  m_Mesh: '+mesh+'\n'
    return s+f'''  m_ProvidesContacts: 0
  serializedVersion: 3
  m_Size: {vec((width,2.018,.042))}
  m_Center: {vec((0,1.025,0))}
'''

def bake(material):
    roots=[];s=''
    for j,(name,style,cross,center,width,direction) in enumerate(portals()):
        n=150000+100*j;roots.append(n)
        rot='{x: 0, y: 0, z: 0, w: 1}' if cross else '{x: 0, y: -0.70710678, z: 0, w: 0.70710678}'
        s+=node(n,name+' · 引戸',100000,[n+10,n+20,n+30],[n+2],pos=vec(center),rot=rot)
        span=width/2+.025
        pocket=direction*(width*.5+span*.5+.012)
        s+=obj(114,n+2,'MonoBehaviour',n)+f'''  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {ref(G/'GearSlidingDoor.cs',11500000,3)}
  m_Name:
  m_EditorClassIdentifier:
  label: {name}
  first: {{fileID: {n+21}}}
  second: {{fileID: {n+31}}}
  width: {width:.7f}
  pocket: {pocket:.7f}
'''
        for k in range(3):
            id=n+(k+1)*10;side=2*k-3
            model=frame(width,name=='餐厨') if not k else panel(span,style,side)
            asset=model.write(f'{style}_{j}_'+['Track','Left','Right'][k])
            pos=(0,0,0) if not k else (side*(width-span)*.5,0,side*.027)
            s+=node(id,['敷居与上轨','左扇','右扇'][k],n,[id+4],[id+2,id+3],pos=vec(pos))
            s+=renderer(id,[material],asset)
            s=physics(s,id,None if k else asset,span)
    return roots,s
