"""Furnished interiors for Kaede House. All pieces use house coordinates."""
import house as H
from house import box,post,rod,face,group,swatch,np,pi,cos,sin,unit,F,U,pot,rf
swatch("""paper:fff4d7 view:cfe8f8 shade:ffd391 glowing:fff3c8 lamp:ffda96 lightwood:c69669
linenBlue:879db6 silk:efe5d3 pearl:fcf4eb rose:d48675 pillow:f8edde sagecloth:a3b9a0
dusk:555d86 creamcloth:f1dcb9 matpad:a35459 bluepad:457177 sofafab:679d9a denimcloth:516884
art:adbacc art2:efbd93 art3:b4cfbe linenGreen:87aea0 tealcloth:90bfb6 wicker:c5985b
wallpaper:e1d7c6 poster:91c3c7 panel:c59465 bookpage:fff0d2 woven:b79278 softgray:babac3""")
softNormals={}
def surface(c,p,n):
    softNormals[H.G,len(H.data[H.G])]=n
    face(c,*p)
def sp(x,a):return np.sign(x)*abs(x)**a
def pad(c,x,y,z,w,d,h,power=.39,tilt=0,yaw=0,quilt=False):
    # Superellipsoid with turned edges, eased creases and a stitched edge.
    axis=np.array([[cos(tilt),0,sin(tilt)],[0,1,0],[-sin(tilt),0,cos(tilt)]])
    rot=np.array([[cos(yaw),-sin(yaw),0],[sin(yaw),cos(yaw),0],[0,0,1]])@axis
    nu=40 if quilt else 24;nv=16 if quilt else 10
    u=np.arange(nu)[None,:]*2*pi/nu+.000002
    v=np.linspace(-pi/2,pi/2,nv+1)[:,None]
    a=sp(np.cos(v),power)*sp(np.cos(u),power)
    b=sp(np.cos(v),power)*sp(np.sin(u),power)
    e=sp(np.sin(v),power)+np.zeros_like(a)
    a[[0,-1]]=0;b[[0,-1]]=0
    p=np.stack([w*.5*a,d*.5*b,h*.5*e],axis=-1)
    if quilt:
        p[:,:,2]+=(.006*np.sin(9*a+3*b)+.007*np.cos(8*b-3*a)+.008*np.cos(14*a+7*b)*a*a)*(e>.1)
        p[:,:,0]+=.014*np.cos(17*b)*a*a
    p=p@rot.T+[x,y,z]
    du=np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)
    dv=np.gradient(p,axis=0)
    n=np.cross(du,dv);n[0]=-rot[:,2];n[-1]=rot[:,2]
    n/=np.linalg.norm(n,axis=-1)[:,:,None]
    for j in range(nv):
        for i in range(nu):
            ix=[(j,i-1),(j,i),(j+1,i),(j+1,i-1)]
            if j==0:ix.pop(0)
            if j==nv-1:ix.pop(-1)
            surface(c,[p[t] for t in ix],[n[t] for t in ix])
def lamp(x,y,z,drop,r):
    rod('bronze',(x,y,z-.055),(x,y,z),.092,N=16)
    rod('smoke',(x,y,z-drop),(x,y,z),.01)
    p=z-drop
    rod('lamp',(x,y,p),(x,y,p+r*.84),r,r*.69,32)
    for t in [0,.19,.47,.72,.848]:
        rod('walnut' if t in (0,.848) else 'honey',(x,y,p+r*t),(x,y,p+r*t+.014),r*(1-.368*t)+.004,N=32)
    rod('glowing',(x,y,p-.012),(x,y,p),r*.93,N=32)
curtains={}
tassels={}
def curtain(origin,axis,w,h,c,*,right=None,floor=None):
    # Rounded folds, hem and tiebacks. Axis is the viewer’s right when looking out.
    start=len(H.data[H.G])
    A=np.array(origin);u=np.array(axis,float);z=np.array([0,0,1]);v=np.cross(u,z)
    def point(a,b,t):return A+a*u+b*v+t*z
    rod('walnut',point(-w/2-.144,.12,h+.097),point(w/2+.144,.12,h+.097),.022,N=12)
    for s in (-1,1):
        x=s*w/2
        for j in range(9):
            a=x-s*(j/8*.28*w-.101)
            if j==0:
                # Use the outboard hanger as a return to the solid wall above the window.
                axis=int(np.argmax(abs(v)))
                edge='xy'[axis]+('-' if v[axis]>0 else '+')
                with H.fixture('curtain bracket',edge,A[axis],height=A[2]+h+.097,bracket=True):
                    rod('bronze',point(a,.12,h+.005),point(a,.12,h+.113),.014)
            else:
                rod('bronze',point(a,.12,h+.005),point(a,.12,h+.113),.014)
        for j in range(24):
            for k in range(12):
                def vertex(i,l):
                    m=i/24;f=l/12
                    fold=7*pi*m+.25*sin(5*f)
                    pinch=np.exp(-((f-.38)/.17)**2)
                    width=(.162+.108*f-.114*pinch)*w+.073
                    a=x+s*(.103-m*width)
                    b=.139+.057*sin(fold)*(1-pinch*.53)+.036*cos(4*f)+.083*f
                    t=(h+.165)*f-.114+.032*cos(fold)*(1-f)
                    norm=unit(v+u*s*2*cos(fold))
                    return point(a,b,t),norm
                row=[vertex(j,k),vertex(j+1,k),vertex(j+1,k+1),vertex(j,k+1)]
                if j==0 and k==4:tie=len(H.data[H.G])
                if s==1:row.reverse()
                p,n=zip(*row)
                surface('honey' if k==4 else c,p,n)
        a=x+s*.053
        cord=len(H.data[H.G])
        rod('amber',point(a,.242,h*.36),point(a,.242,h*.36-.215),.008)
        rod('saffron',point(a,.242,h*.36-.286),point(a,.242,h*.36-.19),.029,.012,10)
        tassels.setdefault(H.G,[]).append((tie,slice(cord,len(H.data[H.G]))))
    curtains.setdefault(H.G,[]).append((slice(start,len(H.data[H.G])),right,floor))
def frame(c,x,y,z,w,h,side=1,*,wall,center=None,height=None):
    # Four orientations, looking onto north, south, east or west walls.
    def panel(color,margin,t0,t1):
        a,b=w/2-margin,h/2-margin
        if abs(side)==1:box(color,x-a,min(y-side*t0,y-side*t1),z-b,x+a,max(y-side*t0,y-side*t1),z+b)
        else:box(color,min(x-side*t0/2,x-side*t1/2),y-a,z-b,max(x-side*t0/2,x-side*t1/2),y+a,z+b)
    with H.fixture('picture','y+' if side==1 else 'x+',wall,center=center,height=height):
        panel('walnut',0,0,.039)
        panel('snow',.029,.039,.043)
        panel(c,.071,.043,.046)
def cup(x,y,z,c='snow'):
    rod(c,(x,y,z),(x,y,z+.109),.041,.053,18)
    rod('end',(x,y,z+.109),(x,y,z+.111),.044,N=16)
    for i in range(8):
        def h(j):return (x+.044+.038*sin(pi*j/8),y,z+.054+.033*cos(pi*j/8))
        rod(c,h(i),h(i+1),.008,N=6)
def books(x,y,z,count):
    for i in range(count):
        w=.049+.009*cos(4*i);h=.21+.044*sin(i*2)+.02*cos(i)
        col=['plum','denim','ivory','amber','sage','blue','clay'][i%7]
        box(col,x,y,z,x+w,y+.157,z+h)
        for s in (.14,.76,.84):box('bookpage',x+.003,y-.002,z+s*h,x+w-.003,y,z+s*h+.005)
        box('bookpage',x+.004,y+.009,z+h,x+w-.004,y+.151,z+h+.002)
        x+=w+.004
def shelf(x,y,z,w):
    box('teak',x,y,z,x+w,y+.243,z+.045)
    for j in (x+.059,x+w-.106):
        box('bronze',j,y+.01,z-.216,j+.037,y+.244,z)
        rod('bronze',(j+.018,y+.017,z-.195),(j+.018,y+.211,z),.012)
    books(x+.096,y+.038,z+.045,int((w-.366)/.056))
    pot(x+w-.14,y+.105,z+.045,.075,True)
def wallclock(x,y,z):
    rod('walnut',(x,y,z),(x,y-.059,z),.218,N=48)
    rod('ivory',(x,y-.059,z),(x,y-.062,z),.192,N=48)
    def at(a,r):return (x+r*sin(a),y-.069,z+r*cos(a))
    for i in range(12):rod('bronze',at(i*pi/6,.159),at(i*pi/6,.181),.006)
    for a,r in [(-1,.111),(1.07,.148)]:rod('ink',at(a,0),at(a,r),.007)
    rod('gold',(x,y-.07,z),(x,y-.081,z),.013)
def bedding(x,y,w,c):
    pad('pearl',x+w/2,y+1.016,U+.385,w,2.028,.233,.23)
    pad(c,x+w/2,y+.713,U+.476,w+.086,1.603,.276,.29,quilt=True)
    pad('pillow',x+w/2,y+1.426,U+.596,w+.068,.242,.112,.36,quilt=True)
    for t in ([] if w>1.4 else [.5]):
        pad('pillow',x+w*t,y+1.765,U+.595,w*.404 if w>1.4 else w*.74,.474,.241,.55,yaw=.067*sin(t*12))
        pad(c,x+w*t,y+1.605,U+.72,.396,.202,.327,.64,yaw=-.087)
def tasklight(x,y,z):
    rod('iron',(x,y,z),(x,y,z+.023),.093,N=18)
    rod('bronze',(x,y,z+.023),(x+.099,y,z+.383),.013)
    rod('bronze',(x+.099,y,z+.383),(x-.123,y,z+.506),.014)
    rod('fern',(x-.123,y,z+.384),(x-.123,y,z+.528),.109,.044,18)
    rod('glowing',(x-.123,y,z+.377),(x-.123,y,z+.386),.103,N=18)
def desk(x,y,sgn):
    tasklight(x+.263,y,4.102)
    box('teak',x-.21,y-.135,4.099,x+.13,y+.118,4.121)
    for i in (-1,1):
        post('bookpage',x-.041+i*.087,y,4.122,.169,.008,.226)
        for j in range(6):post('ash',x-.041+i*.087,y-.07+j*.023,4.13,.118,.001,.003)
    rod('teak',(x-.08,y+.075,4.137),(x+.069,y-.083,4.14),.005)
    pad('linenGreen',x,y+.682*sgn,3.797,.459,.45,.07)
    for s in (-1,1):post('teak',x+s*.199,y+.888*sgn,3.75,.036,.437)
    pad('birch',x,y+.888*sgn,4.097,.46,.061,.207)
# Wall finishes, window treatments and lighting.
for floor,z in [('Ground',F),('Upper',U)]:
    group(floor+'/Joinery')
    for h,s in [(z,.095),(z+2.58,.105)]:
        for x in (-4.35,4.315):box('teak',x,.15 if x<0 else -1.05,h,x+.035,7.05,h+s)
        box('teak',-4.35,7.023,h,4.35,7.05,h+s)
        box('teak',1.20,-1.05,h,4.35,-1.021,h+s)
    for x,y in [(-4.299,.18),(-4.299,6.99),(4.293,-.994),(1.243,-.998),(4.296,6.98)]:
        post('teak',x,y,z,.079,2.69)
    for x,y,r in [(-.51,1.01,.15),(.052,6.45,.136),(2.711,5.146,.201)]:
        rod('teak',(x,y,z+2.614),(x,y,z+2.69),r,N=24)
        rod('glowing',(x,y,z+2.599),(x,y,z+2.614),r*.9,N=24)
    for x,y in [(-1.20,1.49),(-1.20,3.25)] if z==F else [(-.971,1.83),(-.971,4.012)]:
        with H.fixture('switch','x-',(-1.28 if z==F else -1.04)+.061,
                       center=2.36 if z==F and y==3.25 else None):
            box('ivory',x-.026,y,z+1.12,x,y+.089,z+1.238)
            box('snow',x,y+.018,z+1.137,x+.011,y+.068,z+1.219)
group('Ground/LivingDecor')
curtain((-2.76,.15,.55),(-1,0,0),2.76,2.08,'linenGreen',right=-1.28-.061,floor=F)
curtain((-4.35,1.92,1.14),(0,1,0),1.81,1.43,'linenGreen')
H.arrangement('coffee')
# Keep the base on the flat area between the tabletop grooves.
with H.fixture('coffee cup','z-',.8463,offset=(0,-.18,0)):
    cup(-2.99,2.296,.852)
H.arrangement()
frame('art3',-1.35,1.472,2.222,1.024,.896,2,wall=-1.28-.061)
H.arrangement('dining')
# Dining area, runner and crockery
lamp(-2.53,4.56,3.14,.821,.299)
box('woven',-2.668,4.133,1.198,-2.393,4.99,1.201)
for x in [-3.01,-2.05]:
    for s in [-1,1]:
        with H.fixture('dining cup','z-',1.1975):
            cup(x+.181,4.56+s*.202,1.20,'blue')
        for a in [-.163,-.145]:
            with H.fixture('chopstick','z-',1.1975):
                rod('walnut',(x+a,4.56+s*.121,1.211),(x+a,4.56+s*.345,1.211),.004)
H.arrangement('kitchen')
for x in [-4.30,-3.751,-3.202]:
    with H.fixture('wall cabinet','y+',7.05,offset=(0,0,.016)):
        box('birch',x,6.733,2.712,x+.54,7.047,3.12)
        box('ivory',x+.01,6.719,2.726,x+.531,6.735,3.098)
        post('smoke',x+.273,6.695,2.761,.158,.016,.031)
H.arrangement()
with H.fixture('clock','y+',7.05):
    wallclock(-.236,7.044,2.521)
# Washitsu: tokonoma, ceiling grid, tea set
group('Ground/Washitsu')
lamp(2.778,1.28,3.14,.68,.341)
for j in range(8):box('teak',1.174,-.985+.608*j,3.062,4.35,-.94+.608*j,3.138)
for x in (1.223,2.004,2.785,3.566,4.292):box('teak',x,-1.046,3.087,x+.045,3.48,3.131)
H.arrangement('tea')
for x,y in [(2.77,.539),(2.77,2.115),(1.86,1.566),(3.78,1.31)]:pad('matpad',x,y,F+.117,.581,.57,.123,.48,yaw=.075*sin(y*2+x))
rod('end',(2.77,1.31,.862),(2.77,1.31,.884),.239,N=32)
pad('sage',2.732,1.30,.966,.225,.218,.165,.94)
rod('jade',(2.732,1.30,1.028),(2.732,1.30,1.054),.071,.055,18)
rod('sage',(2.732,1.30,1.053),(2.732,1.30,1.078),.018)
rod('sage',(2.8,1.30,.95),(2.91,1.30,1.028),.039,.021)
for x,y in [(2.58,1.088),(3.06,1.54),(3.18,1.12)]:
    rod('snow',(x,y,.862),(x,y,.94),.034,.045,N=16)
    rod('olive',(x,y,.94),(x,y,.943),.037,N=16)
H.arrangement()
box('walnut',1.22,2.907,F+.063,4.30,3.45,.702)
box('birch',1.24,2.912,.702,4.28,3.44,.742)
for x in [1.27,3.016,4.26]:post('teak',x,2.942,.71,.083,2.43)
for x in [3.09,3.65]:
    box('cream',x,2.972,.746,x+.545,3.026,2.868)
    rod('smoke',(x+.275,2.97,1.557),(x+.275,2.946,1.557),.041,N=16)
frame('art2',2.131,3.446,1.946,.779,1.811,wall=3.52-.061)
pot(1.543,3.16,.742,.142,True)
for x in (1.59,4.14):
    rod('bronze',(x,-.639,.513),(x,-.639,.561),.148,N=20)
    rod('lamp',(x,-.639,.561),(x,-.639,1.041),.14,.117,N=24)
    for j in range(7):rod('walnut',(x,-.639,.558+j*.079),(x,-.639,.574+j*.079),.143-.003*j,N=24)
# Landing
group('Ground/HallDecor')
# Stay below the slab opening or above the upper skirting along the stairwell.
for j,(center,height) in enumerate([(2.81,2.16),(3.57,2.76),(4.96,3.85)]):
    frame(('art','art2','art3')[j],1.052,2.877+j*.897,2.348+.665*j,.52,.652,2,
          wall=(1.115 if j<2 else 1.116)-.061,center=center,height=height)
# Bedrooms
group('Upper/Bedding')
H.arrangement('main')
bedding(-3.868,1.273,1.824,'denimcloth')
H.arrangement('kids')
bedding(-3.999,4.81,1.069,'sagecloth')
H.arrangement('study')
bedding(2.902,1.492,1.119,'rose')
group('Upper/BedroomDecor')
curtain((-2.51,.15,3.375),(-1,0,0),2.96,2.16,'linenBlue',right=-1.04-.061,floor=U)
curtain((-4.35,1.92,4.04),(0,1,0),1.81,1.43,'linenBlue')
curtain((2.775,-1.05,4.06),(-1,0,0),2.07,1.42,'silk')
curtain((4.35,.73,4.18),(0,-1,0),1.43,1.29,'silk')
curtain((-4.35,5.30,4.19),(0,1,0),1.75,1.26,'creamcloth')
curtain((-2.17,7.05,4.23),(1,0,0),2.25,1.12,'creamcloth',right=-1.04-.061)
for i in range(3):frame(('art','art2','art3')[i],-3.607+i*.645,3.613,5.086,.541,.842,wall=3.68-.061)
H.arrangement('main')
rod('walnut',(-1.6,3.22,3.922),(-1.6,3.22,3.969),.12,N=18)
rod('bronze',(-1.6,3.22,3.964),(-1.6,3.22,4.253),.023)
rod('shade',(-1.6,3.22,4.17),(-1.6,3.22,4.436),.189,.115,32)
H.arrangement()
lamp(-2.717,1.311,6.04,.33,.272)
for x,y in [(2.679,1.04),(-2.485,5.125)]:lamp(x,y,6.04,.39,.244)
frame('art',3.486,3.875,5.221,.863,.906,wall=3.94-.061)
frame('art2',-1.112,5.34,5.108,.845,.754,2,wall=-1.04-.061,center=6.18)
H.arrangement('shelf')
with H.fixture('bookshelf','y+',3.94-.061):
    shelf(1.265,3.628,5.393,1.357)
H.arrangement('writing')
desk(2.53,-.626,1)
H.arrangement('homework')
tasklight(-1.886,6.47,4.102)
