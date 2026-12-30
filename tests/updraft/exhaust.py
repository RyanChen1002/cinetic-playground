"""Camera-facing exhaust, condensation vortices and the river wake."""
from math import sin,cos,pi
import numpy as np
from geometry import V,unit
from flight import path
from stage import phase,travel

def effects(t,i,u,eye,lens,rig):
    rows=[]
    side=unit(lens[:,0])
    up=unit(lens[:,1])

    def ribbon(p,w,kind,strength,direction=None,progress=None):
        count=len(p)
        prog=np.linspace(0,1,count) if progress is None else progress
        a=np.broadcast_to(direction,(count,3)) if direction is not None else unit(np.cross(p-eye,np.gradient(p,axis=0)))
        if direction is None:
            # Keep adjacent sections facing the same way at the crest of a bend.
            signs=np.sign((a[1:]*a[:-1]).sum(1))
            a[1:]*=np.cumprod(np.where(signs==0,1,signs))[:,None]
        a=a*np.broadcast_to(w,(count,))[:,None]
        info=np.stack([prog,np.full(count,kind),np.full(count,strength)],1)
        left=np.column_stack([p-a,-np.ones(count),info])
        right=np.column_stack([p+a,np.ones(count),info])
        rows.append(np.stack([left[:-1],right[:-1],right[1:],left[:-1],right[1:],left[1:]],axis=1).reshape(-1,7))

    def flash(pt,size,power):
        ribbon(np.stack([pt-size*up,pt+size*up]),size,2,power,side)
        ribbon(np.stack([pt-size*up*.075,pt+size*up*.075]),size*2.56,3,power*.56,side)

    if i==6 and u>.03:
        f=np.linspace(0,1,110)
        p=np.array([path(i,u-min(u-.008,1.47)*a) for a in f])
        k=travel(u,.04,.49)*(1.-travel(u,1.76,2.48))
        depth=np.linalg.norm(eye-p,axis=1)
        ribbon(p,(.009+.014*f)*depth,4,k)
        flash(p[0],depth[0]*.096,k*2.22)
        if u>.83:
            return np.concatenate(rows).astype('f4')

    thrust=(1-.86*travel(u,.04,.95)+1.29*travel(u,2.,2.47)) if i==3 else 1.
    if i==4:thrust+=.69*(1-travel(u,.01,.73))
    if i==5:thrust+=.69*travel(u,2.26,2.74)
    if i==6:thrust=1.42*(1.-travel(u,.27,.855))
    if i==0:thrust+=.8*travel(u,1.01,1.69)
    center=rig[0][:3,3]
    for j,s in enumerate([-1,1]):
        a=rig[10+j]
        start=(a@V(-.314,0,0,1))[:3]
        forward=unit(a[:3,0]-.093*a[:3,1])
        bright=(1.+.044*sin(t*49.+j))*thrust
        flame=1.64*bright
        f=np.linspace(0,1,21)
        p=start-forward*(f*flame)[:,None]+a[:3,1]*(f**2*.013*np.sin(f*11.-t*36))[:,None]
        ribbon(p,.115*(1.-f*.76),0,.65+.16*bright)
        flash(start-forward*.064,.31+bright*.119,.94*bright)
        f=np.linspace(0,1,42)**1.72
        dist=f*(17 if i!=0 else 28.)*thrust
        p=start-forward*dist[:,None]
        p+=a[:3,1]*(dist**1.26*(.012*np.sin(dist*.23-t*4.1+j)+.008))[:,None]
        p+=a[:3,2]*(dist**1.18*(.015*s+.007*np.cos(dist*.23+t*2.+j)))[:,None]
        ribbon(p,.056+.038*dist,1,.68*thrust,progress=f)
        tip=(a@V(-.55,.132,.425*s,1.))[:3]
        D=f*11*thrust
        wing=tip-a[:3,0]*D[:,None]+a[:3,2]*(D*(.043*s+.012*np.sin(t*4.-D*.63)))[:,None]
        ribbon(wing,.009+.011*D,5,thrust*.56,progress=f)

    # Spray rises in two sheets. Drops follow a ballistic arc out of the trough.
    if i==1 and center[1]<5.1:
        rng=np.random.default_rng(542)
        amount=1.-travel(center[1],1.8,5.09)
        d=rig[0][:3,0].copy()
        d[1]=0
        d=unit(d)
        ortho=np.cross(d,V(0,1,0))
        count=710
        random=rng.random((count,6))
        age=(.76*random[:,1]+t*3.4)%.76
        lifetime=age/.76
        reach=(age*(4.+random[:,0]*2.8)+.34)*np.sign(random[:,4:5]-.5).ravel()
        p=(center+ortho*reach[:,None])-d*(age*9+random[:,2]*.54)[:,None]
        p[:,1]=.016+amount*(age*(1.3+random[:,3]*7.5)-7.6*age**2)
        w=(.003+.017*random[:,5])*(1-lifetime)*amount
        # Soft, elongated droplets with a footprint limited near the lens.
        w=np.minimum(w,np.linalg.norm(eye-p,axis=1)*.0055)
        long=d*w[:,None]*5.2
        height=unit(np.cross(eye-p,d))*w[:,None]
        def corner(x,y):
            return np.column_stack([p+long*x+height*y,np.full(count,x),np.full(count,y),
                                    np.full(count,6.),(1.-lifetime)*amount])
        a,b,c,e=corner(-1,-1),corner(-1,1),corner(1,1),corner(1,-1)
        rows.append(np.stack([a,b,c,a,c,e],axis=1).reshape(-1,7))
        for s in [-1,1]:
            f=np.linspace(0,1,51)
            p=center-d*(f*11)[:,None]+s*ortho*(.21+f*4.22)[:,None]
            p[:,1]=.047
            ribbon(p,.16+.27*f,5,amount*.64,ortho)
    return np.concatenate(rows).astype('f4')
