"""Read the glTF skeleton, walk loop, photographed skin and rigid attachments."""
from io import BytesIO
import json
from pathlib import Path
from struct import unpack_from
import numpy as np
from PIL import Image

SRC = Path(__file__).resolve().parent
MODEL = SRC.parent/'out/street/realistic-scanner.glb'
def rotation(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])

def matrices(q):
    q=q/np.linalg.norm(q,axis=1)[:,None]
    x,y,z,w=q.T
    return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)],
                     [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)],
                     [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]]).transpose(2,0,1)

class Walker:
    def __init__(self):
        raw=MODEL.read_bytes()
        end=20+unpack_from('<I',raw,12)[0]
        g=json.loads(raw[20:end])
        data=memoryview(raw)[end+8:]
        def view(index):
            v=g['bufferViews'][index]
            a=v.get('byteOffset',0)
            return data[a:a+v['byteLength']]
        def array(index):
            a=g['accessors'][index]
            dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
            n={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
            size=np.dtype(dt).itemsize
            stride=g['bufferViews'][a['bufferView']].get('byteStride',n*size)
            return np.ndarray((a['count'],n),dtype=dt,buffer=view(a['bufferView']),
                              offset=a.get('byteOffset',0),strides=(stride,size))
        self.images=[bytes(view(k['bufferView'])) for k in g['images']]
        skin=g['skins'][0]
        self.joints=skin['joints']
        self.inverse=array(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.nodes=nodes=g['nodes']
        self.rest=np.zeros((len(nodes),7))
        self.scale=np.ones((len(nodes),3))
        self.links=[]
        self.stride=nodes[0]['extras']['strideMetres']
        for i,node in enumerate(nodes):
            self.rest[i]=node.get('translation',[0]*3)+node.get('rotation',[0,0,0,1])
            self.scale[i]=node.get('scale',[1]*3)
            for child in node.get('children',[]):
                assert child>i
                self.links.append((i,child))
            if 'skin' in node: body=g['meshes'][node['mesh']]['primitives'][0]
        self.parts=[]
        def part(mesh,node_id,kind):
            a={k:array(v) for k,v in mesh['attributes'].items()}
            pos=a['POSITION']
            count=len(pos)
            face=array(mesh['indices']).ravel() if 'indices' in mesh else np.arange(count)
            fixed=np.tile([node_id,0,0,0],(count,1))
            self.parts.append((np.column_stack([pos,a['NORMAL'],a['TEXCOORD_0'],
                        a.get('COLOR_0',np.ones_like(pos)),a.get('JOINTS_0',fixed),
                        a.get('WEIGHTS_0',np.tile([1,0,0,0],(count,1))),np.full(count,kind)]),face))
        part(body,0,0)
        self.attach=[]
        for i,n in enumerate(nodes):
            if 'mesh' in n and 'skin' not in n:
                m=g['meshes'][n['mesh']]['primitives'][0]
                part(m,len(self.joints)+len(self.attach),m['material']+1)
                self.attach.append(i)
        self.vertices=np.concatenate([a for a,b in self.parts]).astype('f4')
        offsets=np.cumsum([0]+[len(a) for a,b in self.parts])
        self.triangles=np.concatenate([b+int(offsets[i]) for i,(a,b) in enumerate(self.parts)]).astype('u4')
        foot=self.parts[0][0]
        foot=foot[foot[:,1]<10]
        self.solids=foot[:,:3]
        self.weights=foot[:,15:19]
        self.skin_ids=foot[:,11:15].astype('i4')
        self.clips=[]
        for anim in g['animations']:
            tracks=[]
            for chan in anim['channels']:
                s=anim['samplers'][chan['sampler']]
                target=chan['target']
                times=array(s['input']).ravel()
                keys=array(s['output']).astype(float)
                quaternion=target['path']=='rotation'
                if quaternion:
                    for i in range(1,len(keys)):
                        if keys[i-1]@keys[i]<0: keys[i]*=-1
                tracks.append((target['node'],slice(3,7) if quaternion else slice(0,3),times,keys))
            self.clips.append((max(float(k[2][-1]) for k in tracks),tracks))
        self.period=self.clips[0][0]

    def sample(self,t,clip=0):
        duration,tracks=self.clips[clip]
        t=t%duration
        tr=self.rest.copy()
        for node,region,times,vs in tracks:
            if len(times)<2: tr[node,region]=vs[0]
            else:
                k=min(len(times)-1,max(1,times.searchsorted(t)))
                s=(t-times[k-1])/(times[k]-times[k-1])
                tr[node,region]=vs[k-1]+(vs[k]-vs[k-1])*s
        return tr

    def animate(self,t,origin=(0,0,0),angle=0,turn=0,look=0,stop=0,lower=0,blink=0):
        tr=self.sample(t)
        if stop>0:
            hold=self.sample(t,1)
            hold[np.sum(tr[:,3:]*hold[:,3:],axis=1)<0,3:]*=-1
            tr=tr+stop*(hold-tr)
        m=np.tile(np.eye(4),(len(tr),1,1))
        m[:,:3,:3]=matrices(tr[:,3:])*self.scale[:,None,:]
        m[:,:3,3]=tr[:,:3]
        for parent,i in self.links:
            m[i]=m[parent]@m[i]
            if i in (9,52,54,19,21,13,15):
                amount={9:look,52:lower,54:-lower*.42,19:.56*blink,21:.56*blink,13:.10,15:.10}[i]
                c,s=np.cos(amount),np.sin(amount)
                m[i,:3,:3]=rotation(turn if i==9 else 0)@np.array([[1,0,0],[0,c,-s],[0,s,c]])@m[i,:3,:3]
        bones=np.concatenate([m[self.joints]@self.inverse,m[self.attach]])
        f=np.einsum('bn,bnij->bij',self.weights,bones[self.skin_ids])
        points=np.einsum('bij,bj->bi',f[:,:3,:3],self.solids)+f[:,:3,3]
        floor=points[:,1].min()
        feet=[]
        for side in (-1,1):
            subset=points[self.solids[:,0]*side>0]
            p=subset.mean(0)
            p[1]=subset[:,1].min()
            feet.append(p)
        base=np.array(origin)-[0,floor,0]
        r=rotation(angle)
        bones[:,:3,:]=r@bones[:,:3,:]
        bones[:,:3,3]+=base
        return bones,np.array(feet)@r.T+base,m[:,:3,3]@r.T+base
