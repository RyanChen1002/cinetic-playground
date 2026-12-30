"""Camera choreography, blocking and rig controls in absolute seconds."""
from math import sin,cos,pi
from geometry import V,rx,ry,rz,unit,transform
from stage import travel as ease, phase, track, arrive
import numpy as np

CUTS=(0,2.5,5.5,8,10.5,13.25,16.5,20)

def hermite(t,*keys):
    return track(t,[(a,V(*b),V(*c)) for a,b,c in keys])

def path(i,u):
    if i==0:
        return hermite(u,(-.6,(-328,135,716),(109,-8,-2)),(0,(-258,130,713),(116,-14,-4)),
                       (1,(-155,105,675),(66,-39,-104)),(2.5,(-126,13,462),(-20,-46,-160)))
    if i==1:
        return hermite(u,(-.5,(-113,15,521),(-30,-35,-158)),(0,(-129,5,441),(-43,-11,-161)),
                       (.91,(-203,1.62,299),(-96,0,-148)),(1.95,(-290,3,139),(-44,6,-155)),
                       (3,(-300,61,-18),(31,118,-127)))
    if i==2:
        return hermite(u,(-.7,(-385,5,34),(64,45,-20)),(0,(-330,61,-1),(76,128,-21)),
                       (1.3,(-196,226,-6),(117,107,3)),(2.5,(-97,347,-13),(36,37,-18)))
    if i==3:
        return hermite(u,(-.5,(-126,315,-16),(34,52,-9)),(0,(-110,336,-20),(18,22,-8)),
                       (1.2,(-100,349,-26),(3,2,-3)),(2.12,(-98,347,-29),(3,-7,-1)),
                       (2.5,(-94,354,-30),(25,57,-7)))
    if i==4:
        return hermite(u,(-.6,(-118,307,-22),(23,50,-5)),(0,(-104,352,-27),(28,76,-11)),
                       (1,(-53,497,-66),(65,172,-55)),(2.75,(136,759,-183),(173,100,-71)))
    if i==5:
        return hermite(u,(-.6,(-580,449,179),(135,85,-47)),(0,(-498,495,151),(144,67,-43)),
                       (1.7,(-207,544,105),(179,-12,0)),(3.25,(149,622,85),(323,171,-66)))
    return hermite(u,(-.24,(-14,151,1186),(13,6,-49)),(0.,(-10.7,153,1174),(10,6,-51)),
                   (.35,(-7.,157,1134),(26,25,-176)),(.94,(64,215,934),(236,170,-421)),
                   (1.71,(313,476,663),(330,618,-247)),(3.5,(853,1683,511),(206,800,-107)))

def tangent(i,u):
    return unit(path(i,u+.001)-path(i,u-.001))

def blocking(time):
    i=min(6,max(0,np.searchsorted(CUTS,time,side='right')-1))
    u=time-CUTS[i]
    pos=path(i,u)
    d=tangent(i,u)
    yaw=np.arctan2(-d[2],d[0])
    pitch=np.arcsin(d[1])
    reach,flare,hover,bank,roll=0.,.0,.0,0.,0.
    shift=V(.0,.0)
    zoom=1
    if i==0:
        bank=.88*sin(u*2.12-.36)
        roll=.19*sin(u*1.8+.33)
        offset=V(.81-.98*u,.23+.52*sin(u*1.6),1.76+u*.84)
        offset+=V(-2,1.8,13.8)*phase(u,1.3,2.5)**2.5
        fov=40+u*1.5
        shift=V(.02*sin(u*3.),.035+.11*u/2.5)
        reach=.96*(1-ease(u,.6,1.5))
        flare=.31
    elif i==1:
        bank=.86*sin(u*2.25-.54)
        roll=-.31*sin(2.3*u-.6)
        offset=ry(yaw)@V(-3.38-.77*cos(u*2.3),.30+.50*cos(2*u)-1.06*ease(u,2.12,3),1.19*cos(u*2.52))
        fov=50
        shift=V(-.12*sin(u*2.3),-.06+.22*ease(u,1.92,2.82))
        flare=.52+.41*sin(u*2.1)
        reach=ease(u,1.97,2.82)
    elif i==2:
        bank=-.6+.83*sin(2.48*u-.6)
        roll=.09+.32*sin(u*2.25)
        k=ease(u,.05,2.32)
        offset=ry(yaw)@rz(pitch)@V(1.72-.61*k,.14-.29*k,.73+1.60*k)
        fov=41-6*sin(.3+u*1.04)
        shift=V(-.085+.082*k,.008+.149*ease(u,.44,1.51))
        reach=.95*(1-ease(u,.38,1.4))
        flare=.14+.67*ease(u,.34,1.94)
    elif i==3:
        yaw=.12+.67*u/2.5
        pitch=track(u,[(0,.62,.33),(.92,1.30,.21),(1.58,1.34,-.15),(2.1,.97,-.25),(2.5,1.32,1.2)])
        bank=-.35+.24*u
        roll=-.18+.135*u
        turn=.32+.74*u
        offset=ry(turn)@V(0,1.31-.91*u,4.74-1.20*ease(u,.3,2.4))
        fov=39
        hover=arrive(u,0,.96)*(1-ease(u,1.93,2.47))
        flare=.27+.73*sin(1.27*u)**2
        reach=ease(u,1.94,2.42)
        shift=V(.035,.03)
    elif i==4:
        roll=.62*sin(2.15*u+.49)
        bank=.85*sin(3.09*u)
        angle=.38+u*1.39
        distance=3.9-.81*sin(u*2.4)
        offset=ry(angle)@V(0,4.22-3.85*ease(u,.3,2.75),distance)
        fov=43
        reach=1-.92*ease(u,.32,1.21)
        flare=.5*sin(1.09*u)
        shift=V(.07*sin(u*2.),.02)
    elif i==5:
        k=ease(u,.02,2.96)
        roll=-.26*cos(u*2.)
        bank=.55*sin(2.65*u-.7)
        offset=ry(yaw)@V(1.81-2.5*k,-.28+.52*sin(u*1.68),1.54+1.00*k)
        shift=V(-.095+.18*k,.014+.11*(1-arrive(u,0,1.7)))
        fov=36+6*k
        reach=.06+.93*ease(u,.97,1.98)
        flare=.18+.46*sin(u*1.33)**2
        offset+=V(-4.6,-1.3,1.4)*phase(u,2.74,3.25)**3
    else:
        offset=V(0,152,1180)-pos
        fov=47
        shift=V(0,0)
        reach=1
        bank=.64-.45*u
    camera=pos+offset
    if i==6:
        camera=V(-10+u*4,152+3*u,1180-u*12)
        view=unit(V(0,.224,-1))
    else:
        view=unit(-offset)
    side=unit(np.cross(view,V(0,1,0)))
    up=np.cross(side,view)
    half=np.tan(fov*pi/360)
    axes=np.stack([side,up,view],axis=1)@rz(roll)
    axes[:,2]+=axes[:,:2]@shift*half*2
    axes[:,2]=unit(axes[:,2])
    axes[:,0]=unit(np.cross(axes[:,2],axes[:,1]))
    axes[:,1]=unit(np.cross(axes[:,0],axes[:,2]))
    camera_matrix=axes@np.diag([half*16/9,half,1])
    root=transform(pos,ry(yaw)@rz(pitch)@rx(bank)*zoom)
    look=-.88*hover+.05*sin(4*time)
    if i==2: look-=.39*ease(u,.95,1.76)
    return i,u,camera,camera_matrix,root,(look,reach,flare,hover,bank)
