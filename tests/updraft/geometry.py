"""Mesh construction. Y is up, and the pilot's local X axis points forward."""
from math import sin, cos, pi, radians
import numpy as np

V = lambda *a: np.array(a, dtype=float)
def unit(x):
    return x / np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))

def rx(a):
    c,s = cos(a),sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def ry(a):
    c,s = cos(a),sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])

def rz(a):
    c,s = cos(a),sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def transform(pos,axes=np.eye(3)):
    ret=np.eye(4)
    ret[:3,:3]=axes
    ret[:3,3]=pos
    return ret

def axis(x):
    x=unit(x)
    up=V(0,1,0) if abs(x[1])<.99 else V(0,0,1)
    z=unit(np.cross(x,up))
    return np.stack([x,np.cross(z,x),z],axis=1)

class Mesh:
    def __init__(self):
        self.parts=[]
        self.offset=V(0,0,0)
        self.axes=np.eye(3)
        self.bone=0

    def add(self,verts,normals,material,uv=None,seed=0):
        p=np.asarray(verts).reshape(-1,3)
        data=np.empty((len(p),11),'f4')
        data[:,:3]=p@self.axes.T+self.offset
        data[:,3:6]=np.broadcast_to(normals,np.shape(verts)).reshape(-1,3)@self.axes.T
        data[:,6:8]=0 if uv is None else np.asarray(uv).reshape(-1,2)
        data[:,8:]=material,seed,self.bone
        self.parts.append(data)

    def array(self):
        return np.concatenate(self.parts)

    def face(self,points,mat):
        v=np.array(points)
        j=[i for k in range(1,len(v)-1) for i in (0,k,k+1)]
        self.add(v[j],unit(np.cross(v[1]-v[0],v[2]-v[0])),mat)

    def surface(self,rings,mat,smooth=0,uv=None,seed=0):
        rings=np.asarray(rings)
        a,b=rings[:-1,:-1],rings[1:,:-1]
        c,d=rings[1:,1:],rings[:-1,1:]
        normal=unit(np.cross(b-a,c-a)+np.cross(c-a,d-a))
        # Ring order for an outward surface is clockwise as seen along the axis.
        normal=-normal
        pts=np.stack([a,b,c,a,c,d],axis=2)
        n=normal[:,:,None,:]
        if smooth:
            left=unit(normal+np.roll(normal,1,axis=1))
            right=np.roll(left,-1,axis=1)
            n=unit((1-smooth)*n+smooth*np.stack([left,left,right,left,right,right],axis=2))
            if mat==4 and smooth>.95:
                edge=unit(left[1:]+left[:-1])
                edge=np.concatenate([left[:1],edge,left[-1:]],axis=0)
                far=np.roll(edge,-1,axis=1)
                n=np.stack([edge[:-1],edge[1:],far[1:],edge[:-1],far[1:],far[:-1]],axis=2)
        if uv is not None:
            a,b=uv[:-1,:-1],uv[1:,:-1]
            c,d=uv[1:,1:],uv[:-1,1:]
            uv=np.stack([a,b,c,a,c,d],axis=2)
        self.add(pts,n,mat,uv,seed)

    def shell(self,mat,center,profile,N=12,k=.78,ang=0,smooth=.36,rot=np.eye(3)):
        # Rounded polygon sections. Optional offsets allow the shell to sweep.
        th=(np.arange(N+1)/N*2*pi)+ang
        rounded=lambda a:np.sign(a)*abs(a)**k
        y,z=rounded(np.cos(th)),rounded(np.sin(th))
        rings=[]
        for row in profile:
            x,h,w,dy,dz=(*row,*([0]*(5-len(row))))
            rings.append(np.stack([x+0*y,y*h+dy,z*w+dz],axis=1)@rot.T+center)
        self.surface(rings,mat,smooth)
        for r,sign in [(rings[0],-1),(rings[-1],1)]:
            if np.linalg.norm(r[0]-r[N//2])>.0001:
                self.add(np.stack([np.tile(r[:-1].mean(axis=0),(N,1)),r[:-1],r[1:]],axis=1),rot[:,0]*sign,mat)

    def pipe(self,a,b,r,mat,n=8,r2=None):
        x=np.array(b)-a
        h=np.linalg.norm(x)
        r2=r if r2 is None else r2
        self.shell(mat,a,[(0,r,r),(h,r2,r2)],n,k=1,rot=axis(x))

    def gem(self,center,size,mat,n=12,rot=np.eye(3)):
        self.shell(mat,center,[(size[0]*sin(a),size[1]*cos(a),size[2]*cos(a)) for a in np.linspace(-pi/2,pi/2,9)],N=n,k=1,smooth=.88,rot=rot)
