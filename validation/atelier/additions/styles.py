from tailoring import *

# Name, source swatches, base fabric, binding, hardware and sheer overlay.
styles={
3:('奶油三角','RStockings0:1 S190011:4 S188992:1','fff5ef 261f2a d6aa7f ffeee7'),
6:('雾羽开襟','H189550:1 H189640:5','ffedf1 f7cbd4 d3a579 fff1f6'),
7:('朱绳短褶','RShoes0:2 H189640:5','b2172b e72c37 e6b669 d72038'),
10:('圣心十字','H189767:1 H188415:1 H188350:1','17141c 2d2433 d8ccd2 372636'),
11:('月白缎兔','H191836:2 H192602:2 RStockings0:2 H188866:2','fff9f3 e4d8df d9bd85 f9e8ef'),
12:('夜兔菱纹','H191836:1 H192602:1 H189640:7 RShoes9:1','16131d 514c61 bcb9cf 221e34'),
13:('红结细绳','H192645:2 H188639:1','1d1722 c8253c c89f67 251b24'),
14:('烟纱高领','H192645:2 H188639:1 RShoes4:1','1f1d27 393441 9d909c 211b25'),
15:('藏蓝花边','H189640:1','141526 243152 b89c71 262441'),
16:('夜罗蛛网','H189640:4 RShoes20:3 RAccessory34:1','140f19 30202f a69aa8 322130'),
17:('菱网长靴','RShoes9:1','110e17 261e29 95878a 241920')
}
def chest(g,no):
    if no in [3,6,7,11,12,13,15]:
        for side in (-1,1):
            g.cup(side,no,3 if no in (6,13,15) else 0)
            if no==3:g.badge(side)
            g.tape([(side*1.13,944),(side*1.84,953),(side*pi,946)],6 if no!=12 else 17,0,5)
            if no in (3,6,7,13,15):
                z={3:983,6:987,7:935,13:989,15:977}[no]
                g.tape([(side*.65,z),(side*.58,1016),(side*.58,1060),(side*.72,1093)],4.6 if no!=15 else 6,0,6)
            if no==7:
                g.tape([(side*.13,934),(side*.27,1009),(side*.65,1096)],3.6,0,6)
                g.ring(side*.68,938,4.5,2,10)
            if no==13:
                for k in (-1,1):
                    g.tape([(side*.61,989),(side*(.58+k*.38),957),(side*.6,923)],5.1,0,7)
                g.bow(side*.61,987,.55,1,12);g.bow(side*.6,939,.42,1,12)
            if no==15:g.ring(side*.65,979,4.3,2,9)
        g.tape([(-.15,939),(0,933),(.15,939)],6,0,6)
    if no in [3,6,7,10,11,12,13,14]:g.collar(15 if no in (10,14) else 10)
    if no==3:
        g.cloth(1086,1098,6,wave=18,depth=2,pleat=2,mat=0,edge=0)
        g.bow(0,1088,.56,0,14)
        g.field(919,926,mat=1)
    if no==6:
        g.bow(0,1090,.42,1,12)
        for s in (-1,1):
            g.tape([(s*.59,909),(s*1.4,939),(s*2.7,948)],7,1,7)
            g.ring(s*.54,911,4,2,10)
    if no==7:
        g.field(912,919,mat=0,gap=5)
        for s in (-1,1):
            g.tape([(s*1.14,938),(s*.91,911),(s*.20,875)],4,1,6)
            g.tape([(s*.2,875),(s*.05,817)],4,0,6)
            g.ring(s*.2,875,4,2,8)
        g.ring(0,937,5,2,10)
    if no==10:
        g.sleeves()
        g.field(833,919,mat=0,gap=5)
        for side in (-1,1):
            g.badge(side,True)
            g.tape([(side*1.34,911),(side*1.47,966),(side*1.10,1020),(side*.84,1089)],14,0)
            g.tape([(side*.18,914),(side*.60,863),(side*.66,837)],3,1,7)
        for s in (-1,1):
            g.tape([(s*.82,1094),(s*.26,1069),(0,1058)],2.3,2,6)
        g.tape([(0,1060),(0,1029)],5,2,6)
        g.cord(form(np.linspace(-.17,.17,18),1051,7),1.9,2)
    if no in [11,12]:
        g.field(830,932,mat=3 if no==11 else 0,gap=5)
        g.bow(0,1090,.72,0,14)
        for s in (-1,1):
            if no==11:
                g.tape([(s*.12,944),(s*.28,1000),(s*.38,1087)],6,0,6)
                g.tape([(s*1.12,938),(s*.82,887),(s*.26,831)],14,0,7)
                g.tape([(s*.06,922),(s*.26,886),(s*.09,832)],3,2,8)
            else:
                g.tape([(s*.15,925),(s*.98,975),(s*.85,1010),(s*.67,1091)],11,1,8)
                g.tape([(s*.06,921),(s*.70,888),(s*.21,830)],10,1,10)
        if no==12:g.lacing(842,906,.20,5)
        else:g.ring(0,920,7,2,10)
    if no==14:
        g.sleeves(mat=3,snug=True)
        # A straight armhole ran through the inside of the upper arm when lowered.
        # Carry the same bound edge below the crease, keeping the neckline fixed.
        u,vv=axes(66,193)
        theta=(2*u-1)*pi
        top=np.interp(abs(theta),[0,1.56,1.67,1.91,2.09,2.20,2.26,2.32,2.36,pi],
                      [1003,1003,988,970,960,958,963,977,1003,1003])
        z=828+175*vv-(1003-top)*np.clip((vv-.54)/.46,0,1)
        p=form(theta,z,4)
        g.grid(p,3)
        for edge in (p[0],p[-1]):g.cord(edge,1.25,1)
        # A halter ends at the collar, leaving the armholes and gloves separate.
        u,vv=axes(49,61)
        for offset in (0,pi):
            span=[1.56,1.22,.97,.86,1.32] if offset==0 else [pi-2.36,.88,.97,.86,1.32]
            t=offset+(2*u-1)*np.interp(vv,[0,.15,.45,.80,1],span)
            p=form(t,1003+vv*88,4.6)
            g.grid(p,3)
            for edge in (p[:,0],p[:,-1]):g.cord(edge,1,0)
        for s in (-1,1):
            g.tape([(s*.4,1092),(s*.06,1042),(s*.45,1005)],4,0,6)
            g.tape([(s*.83,928),(s*.77,890),(s*.59,829)],2,1,6)
    if no==15:
        for s in (-1,1):
            g.tape([(s*1.32,944),(s*.12,912),(s*1.04,863),(s*1.8,840)],8,0,7)
            g.tape([(s*.84,934),(s*.36,918),(s*.34,902),(s*.89,885)],4,1,8)
            g.ring(s*.58,1052,5.5,2,9)
        g.ring(0,912,5,2,11)
    if no==16:
        g.sleeves(web=True,snug=True)
        g.field(818,927,mat=3,gap=4,trim=False)
        for s in (-1,1):
            g.tape([(s*.1,922),(s*.26,945),(s*.30,978),(s*.28,998),(s*.58,1077)],4,0,5)
            g.tape([(s*1.24,927),(s*1.23,985),(s*.9,1061)],6,0,5)
        g.collar()
        web(g,817,930)
        g.field(819,842,gap=6)
        for s in (-1,1):
            g.tape([(s*.29,839),(0,827),(s*.29,821)],4,2,9)
        g.ring(0,831,5,2,10)
def web(g,lo,hi):
    for j in range(16):
        u=np.linspace(0,1,50)
        t=j*pi/8+.08*sin(pi*u)
        h=lo+(hi-lo)*u
        g.cord(form(t,h,5.4+4*np.exp(-((h-921)/5)**2)*np.clip(-cos(t)*2,0,1)),1.0,0)
    for h in np.linspace(lo+10,hi-7,5):
        theta=np.linspace(-pi,pi,177)
        back=4.3*np.clip(-cos(theta)*2,0,1) if h>919 else 0
        g.cord(form(theta+.08*sin(pi*(h-lo)/(hi-lo)),h+5*cos(16*theta),5.6+back),.93,0)

def lower(g,no):
    if no==3:g.panty(746,.52,.82,0,True)
    if no==6:
        g.panty(743,.51,.82)
        for side in (-1,1):
            span=(.66,pi) if side==1 else (-pi,-.66)
            g.cloth(625,911,7,span,wave=10,depth=5,pleat=6,mat=3,edge=1,fall=-24)
            g.bow(side*.67,894,.57,1,12)
    if no==7:
        g.panty(739,.31,.58)
        g.cloth(760,812,7,wave=21,depth=4,pleat=6,edge=1)
        g.field(800,822,mat=0,gap=9)
        for s in (-1,1):
            g.tape([(s*.18,813),(s*.78,762),(s*.97,709)],5,0,9)
            g.tape([(s*.99,709),(s*.48,740),(s*.12,803)],4,1,8)
            g.ring(s*.96,709,5,2,12)
        g.ring(0,815,9,2,15);g.bow(0,795,.65,1,18)
    if no==10:
        g.panty(768,.72,.92)
        g.field(761,836,gap=5)
        g.cloth(514,801,9,(-.56,.56),wave=9,depth=2,pleat=2,mat=0,edge=1)
        g.cloth(534,800,12,(pi-.82,pi+.82),wave=7,depth=4,pleat=4)
        for s in (-1,1):
            g.cross(s*.27,554)
            g.tape([(s*.49,543),(s*.48,796)],2.5,1,17)
    if no in (11,12):
        g.panty(778,.39 if no==11 else .51,.74)
        g.field(776,834,mat=3 if no==11 else 0,gap=5)
        for s in (-1,1):
            g.tape([(s*.17,725),(s*.4,778),(s*.58,829)],6,1,7)
            g.tape([(s*.48,781),(s*1.45,812),(s*pi,790)],8,0,7)
        if no==11:g.bow(pi,784,1.36,0,18)
        else:g.ring(0,802,6,2,11)
    if no in (13,14):
        g.panty(782,.81,1.1,3)
        g.field(778,831,mat=3,gap=5,trim=False)
        g.field(822,837 if no==14 else 846,mat=0,gap=6)
        if no==13:
            for side in (-1,1):
                g.tape([(side*.48,822),(side*.38,756),(side*.17,694)],4,0,7)
        else:
            for s in (-1,1):g.tape([(s*.58,831),(s*1.02,763)],2,1,7)
    if no==15:
        g.panty(758,.46,.78,3)
        for s in (-1,1):
            g.tape([(s*.46,766),(s*1.05,796),(s*pi,786)],13,0,6)
            g.tape([(s*.12,805),(s*.66,838),(s*1.61,855),(s*pi,853)],8,1,5)
            for h in (775,815,850):
                t=np.linspace(.05,1.57,78)
                g.cord(form(s*t,h+10*sin(1.3*t)+3*cos(24*t),7),1,0)
        g.bow(0,776,.72,0,11)
    if no==16:
        g.panty(752,.54,.91,3)
        g.field(748,823,mat=3,gap=5,trim=False)
        web(g,746,820)
        for s in (-1,1):
            g.tape([(s*.3,817),(s*1.21,758),(s*1.49,679)],6,0,8)
            g.ring(s*1.49,680,5,2,10)
            g.tape([(s*.11,690),(s*.32,734),(s*.67,766)],3,0,7)
def legwear(g,no):
    if no==7:
        g.thigh(593,9)
        # Single-sided diamond mesh over the existing stocking.
        h=np.linspace(182,365,77)
        for k in range(11):
            for turn in (-1,1):
                theta=k*2*pi/11+turn*(h-182)*.018
                g.cord(limb(False,1,theta,h,4.8),.8,0)
        u,vv=axes(5,70)
        for z in (181,362):
            g.grid(limb(False,1,2*pi*u,z+6*vv,5),1)
    if no==11:g.thigh(571,20,True)
    if no==12:g.thigh(560,8,False,True)
    if no==15:g.thigh(613,29,True)
    if no==16:g.thigh(613,30,True)
