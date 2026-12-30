"""A compressed, hand-staged skyline above a procedural riverfront."""
from geometry import Mesh, V, pi, cos, sin, ry
import numpy as np

PEARL=V(-222,0,-91)

def skyline():
    m=Mesh()
    rng=np.random.default_rng(77)
    rand=rng.uniform

    def tower(x,z,rows,mat=0,n=4,rotation=0,smooth=0,seed=None):
        t=np.arange(n+1)*(-2*pi/n)+rotation
        scale=1
        if n==4:
            t=t-pi/4
            scale=2**.5
        verts=[]
        uv=[]
        for row in rows:
            h,a,b,turn,dx,dz=(*row,*([0]*(6-len(row))))
            b=b or a
            X,Z=np.cos(t)*scale*a,np.sin(t)*scale*b
            verts.append(np.stack([x+dx+X*cos(turn)+Z*sin(turn),h+0*t,z+dz+Z*cos(turn)-X*sin(turn)],1))
            perimeter=(4*(a+b) if n==4 else pi*(a+b))
            uv.append(np.stack([np.arange(n+1)*perimeter/n,t*0+h],1))
        m.surface(verts,mat,smooth,np.array(uv),seed if seed is not None else rand(1,500))
        top=verts[-1]
        m.add(np.stack([np.tile(top[:-1].mean(axis=0),(n,1)),top[:-1],top[1:]],axis=1),V(0,1,0),10)

    def box(x,z,y,h,a,b,mat=0,rot=0):
        tower(x,z,[(y,a,b),(h,a,b)],mat,rotation=rot)

    # Oriental Pearl, including the three large inclined legs and elevator shafts.
    x,_,z=PEARL
    def drum(y,u,a,b=None,mat=5):
        tower(x,z,[(y,a),(u,a if b is None else b)],mat,n=32,smooth=.85)
    for k in range(3):
        a=2*pi*k/3+.4
        q=V(cos(a),0,sin(a))
        m.pipe(PEARL+q*16,PEARL+q*16+V(0,283,0),5.2,5,16)
        for d in [-1,1]:
            p=PEARL+q*20+V(-q[2],0,q[0])*d*2.5
            m.pipe(p,p+V(0,285,0),.68,7,6)
        m.pipe(PEARL+q*73,PEARL+q*18+V(0,90,0),8.1,5,16,6.7)
        for h in [135,155,175,195,215]:
            v=PEARL+q*15+V(0,h,0)
            m.gem(v,(8.3,7,8.3),6,12)
            m.pipe(v-V(0,1,0),v+V(0,.5,0),8.5,7,16)
    drum(0,18,47,32,0)
    drum(90,290,13,mat=1)
    for h,r in [(94,43),(274,32),(351,10)]:
        for lo,hi,mat in [(-.999,-.35,6),(-.35,-.24,5),(-.24,-.17,7),(-.17,-.01,1),(-.01,.05,7),(.05,.17,1),(.17,.24,5),(.24,.999,6)]:
            rows=[(h+r*a,r*(1-a*a)**.5) for a in np.linspace(lo,hi,8)]
            tower(x,z,rows,mat,48,smooth=1,seed=r)
        for dh in [-.25,0,.18]:
            drum(h+dh*r-.45,h+dh*r+.45,r*1.018,mat=7)
    drum(294,345,7.2,5)
    for h in [305,311,319,325,335,362,372]:
        drum(h,h+1.5,7,mat=7)
    for i in range(11):
        h=359+i*9.9
        drum(h,h+10,5.2-i*.42,4.82-i*.42,5 if i%2 else 8)
    for h in [124,239,298,349,415,468]:
        m.gem((x,h,z),(1,1.6,1),9)

    # Shanghai Tower. The corners rotate as they narrow toward the crown.
    x,z=278,-435
    def spiral(h,d=0):
        a=73-h*.051+d
        return (h,a,a*.94,h*.00323,5*sin(h*.012),0)
    for lo,hi in zip([0,112,205,291,369,439,501,554,600],[112,205,291,369,439,501,554,600,628]):
        tower(x,z,[spiral(h) for h in np.linspace(lo,hi-3,12)],2,8,.45,.54,32)
        tower(x,z,[spiral(hi-3,.3),spiral(hi,.3)],7,8,.45,.54)
    # Rounded triangular glass has a small central service core.
    tower(x,z,[(0,33),(601,16)],1,24,smooth=.9)
    # Jin Mao, diminishing tiers and octagonal spire.
    x,z=120,-345
    for i in range(13):
        h=30+400*(1-.86**i)
        u=30+400*(1-.86**(i+1))
        r=42-2.38*i
        tower(x,z,[(h if i else 0,r),(u-4,r),(u,r-3)],3,8,.39)
        tower(x,z,[(u-3,r+.6),(u,r+.6)],7,8,.39)
        for a in np.arange(4)*pi/2:
            box(x+r*.9*cos(a),z+r*.9*sin(a),h if i else 0,u,2.1,2.1,5)
    tower(x,z,[(366,11),(389,7),(405,3),(421,1)],5,8)
    m.gem((x,421,z),(1,1,1),9)
    # World Financial Center, trapezoidal opening and cap.
    x,z=444,-490
    tower(x,z,[(0,59,40),(420,36,15)],1)
    for s in [-1,1]:
        tower(x,z,[(420,7,15,0,s*29),(480,3.3,13,0,s*31)],2)
        m.pipe((x+s*59,0,z+40),(x+s*36,420,z+15),1.65,7)
    box(x,z,480,492,34,13,2)
    box(x,z,491,493,34.5,13.5,7)
    # Aurora and surrounding riverfront towers.
    tower(-67,-102,[(0,33),(179,33),(184,31)],4,28,smooth=.8)
    for h in [162,180]:
        tower(-67,-102,[(h,33.6),(h+1,33.6)],7,28,smooth=1)
    for x,z,H in [(-424,-300,313),(-547,-331,227),(26,-305,249),(628,-394,284),(-665,-214,349),(754,-237,245),(-250,-618,283)]:
        tower(x,z,[(0,36),(H-47,36),(H,17)],1,8,.39)
        m.pipe((x,H,z),(x,H+40,z),1,5)
        m.gem((x,H+40,z),(1,1,1),9)
    # A dense street grid. Limit detail on the farther banks.
    for row in range(15):
        z=-51-row*97
        for col in range(-26,27):
            x=col*82+rand(-9,9)
            zp=z+rand(-13,13)
            if any(abs(x-a)<w and abs(zp-b)<d for a,b,w,d in [
                (-222,-91,103,125),(-67,-102,64,64),(278,-435,108,120),
                (120,-345,82,92),(444,-490,80,85),(-424,-300,70,70),(-547,-331,70,70),
                (26,-305,70,70),(628,-394,70,70),(-665,-214,70,70),(754,-237,70,70)]):continue
            h=rand(23,96)+rand(0,165)*min(1,row/4)**1.4
            if abs(x)<480 and row<5:h*=.68
            a,b=rand(13,32),rand(14,32)
            typ=int(rng.integers(0,5))
            N=4 if rand()<.84 else 12
            turn=rand(-.32,.32)
            tower(x,zp,[(0,a,b),(h,a,b)],typ,N,turn)
            if row>8:continue
            tower(x,zp,[(h,a*.78,b*.78),(h+rand(3,14),a*.78,b*.78)],typ,N,turn)
            if rand()<.44:
                tower(x,zp,[(h-2,a+.1,b+.1),(h-.6,a+.1,b+.1)],7,N,turn)
            if h>125:
                m.pipe((x,h,zp),(x,h+26,zp),.68,5,5)
                m.gem((x,h+26,zp),(.7,.75,.7),9,6)
    # West bank and river wall.
    for bank in [-1,1]:
        edge=6 if bank==-1 else 795
        box(0,edge+bank*3400,-8,3,6800,3400,11)
        box(0,edge,-2,4,3650,1.3,5)
        box(0,edge,3,3.6,3560,1.6,7)
        for i in range(-64,65):
            x=i*23
            m.pipe((x,3,edge),(x,9,edge),.115,10,4)
            m.gem((x,9,edge),(.6,.38,.6),7,6)
    for j in range(6):
        for i in range(-19,20):
            h=rand(30,90+46*j)
            if j<4 and abs(i)<7: h*=.30
            box(i*91,854+105*j,0,h,rand(25,40),36,int(rand(0,5)))
    for j in range(8):
        for i in range(-29,30):
            for bank in [-1,1]:
                h=rand(52,270)
                box(i*123+rand(-31,31),400+(1160+j*136)*bank,0,h,rand(31,63),49,int(rand(0,5)))
    for x,z,angle in [(68,248,.15),(-455,219,.17),(-150,569,-.1),(376,550,0),(-745,347,0)]:
        m.axes=ry(angle)
        m.offset=V(x,0,z)
        m.shell(10,(0,0,0),[(-26,1,3),(-23,3,5),(18,3,5),(26,3,1,1)],8)
        box(-4,0,2,6,16,4.3,5)
        box(-4,0,4,5,16.3,4.42,7)
        box(-9,0,6,9,8,3,5)
        m.pipe((-6,7,0),(-6,14,0),.18,10)
    return m.array()
