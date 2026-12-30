"""After Rain. Offscreen OpenGL 3.3 shots assembled with Cinetic Studio."""
from pathlib import Path
from math import pi, sin, cos, tan, radians
from time import monotonic
import argparse, sys, shutil
from io import BytesIO
import numpy as np
from PIL import Image,ImageDraw
import moderngl as gl

from walker import Walker, SRC, MODEL
ROOT=SRC.parents[1]
sys.path.insert(0,str(ROOT/'agent/skills/cinetic-studio/scripts'))
import stage
from stage import travel,phase,arrive

CACHE=SRC.parent/'out'
RATE=.87
CUTS=(0,2.0,5.25,10.)
FPS=60
V=lambda *x:np.array(x,dtype=float)
def unit(a):
    return a/np.linalg.norm(a)

def load(name):return (SRC/name).read_text(encoding='utf8')
QUAD="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,1.,1.);
}
"""
def uniforms(program,**values):
    for k,v in values.items():
        if k not in program:continue
        if isinstance(v,np.ndarray):
            a=v.swapaxes(-1,-2) if v.ndim>=2 else v
            program[k].write(a.astype('f4').tobytes())
        else: program[k].value=v

def frame_axes(sight,roll=0):
    f=unit(sight)
    r=unit(np.cross(f,V(0,1,0)))
    u=np.cross(r,f)
    return np.stack([r*cos(roll)+u*sin(roll),u*cos(roll)-r*sin(roll),f],axis=1)

def projection(eye,lens):
    near,far=.045,150.
    inv=np.linalg.inv(lens)
    view=np.eye(4)
    view[:3,:3]=inv
    view[:3,3]=-inv@eye
    return np.array([[1.,0,0,0],[0,1,0,0],[0,0,(far+near)/(far-near),-2*near*far/(far-near)],[0,0,1.,0]])@view

def shadow(direction,center):
    m=np.eye(4)
    m[:3,:3]=np.diag([.36,.36,.19])@frame_axes(direction).T
    m[:3,3]=-m[:3,:3]@center
    return m

def blocking(t,person):
    second=t>=CUTS[1]
    lane=t>=CUTS[2]
    clock=t*RATE
    distance=clock*person.stride/person.period
    stopped=0.
    yaw,pitch=0.,.055
    if not lane:
        base=V(-3.04+distance,0,-5.18)
        angle=pi*.5
        lamp=V(-.31,2.55,-7.9)
        if not second:
            eye=base+V(.53-.38*t,.18+.038*t,1.98)
            look=base+V(.10,.211+.030*t,0)
            fov=24.5+1.7*t
            aperture=9.
        else:
            u=t-CUTS[1]
            eye=base+V(1.14-.26*u,1.53+.032*sin(u*1.94),2.55-.19*u)
            look=base+V(.14,1.429+.089*travel(u,.75,2.83),0)
            fov=23.2-.55*u
            yaw=-.12+.08*travel(u,1.02,2.01)
            pitch=.42-.35*travel(u,.82,1.91)
            aperture=12.6
    else:
        u=t-CUTS[2]
        # The camera starts just over the phone and reveals the lane.
        base=V(-.365+.042*u,0,-1.33-(distance-CUTS[2]*RATE*person.stride/person.period))
        angle=pi-.04
        lamp=V(-3.2,2.85,-5.37)
        pull=1.-(1.-phase(u,0.,4.75))**2.35
        eye=V(.071+.18*sin(u*.76),1.565-.23*pull,-.49+.21*pull)
        look=base+V(.119+.34*pull,1.577-.24*pull+.267*travel(u,2.07,4.61),-.25)
        fov=25.5+8.7*pull
        yaw=-.04-.14*travel(u,1.8,3.43)
        pitch=.035-.119*travel(u,.5,2.34)
        aperture=13.-12.*travel(u,.36,3.5)
    # Gentle shoulder movement at a different cadence than the subject.
    eye+=V(.007*sin(t*3.37),.009*sin(t*5.13+.66),.013*sin(t*2.31))
    look+=V(.012*sin(3.17*t),.008*sin(t*4.23)+.002*sin(t*13.2),0)
    axes=frame_axes(look-eye,.006*sin(3.13*t)+.0017*cos(9.7*t))
    scale=tan(radians(fov/2))
    lens=axes@np.diag([scale*16/9,scale,1.])
    lower=.61*(1.-travel(t,3.03,4.89))+.48*travel(t,8.16,9.98)
    blink=sum(np.exp(-((t-hit)/.051)**2) for hit in (2.72,4.62))
    pose,feet,joints=person.animate(clock,base,angle,yaw,pitch,stopped,lower,blink)
    return dict(eye=eye,camera=projection(eye,lens),lens=lens,base=base,key=lamp,
                phone=joints[75],leftFoot=feet[0],rightFoot=feet[1],lane=lane,t=t,bones=pose,
                focus=float(np.linalg.norm(look-eye)),aperture=float(aperture),
                centers=joints[[4,7,8,9,10,26,27,28,52,53,54,90,91,97,98]],
                light=shadow(base+V(0,1,0)-lamp,base+V(0,.74,0)))

class Scene:
    def __init__(self,width):
        self.w,self.h=width,width*9//16
        self.person=Walker()
        c=self.c=gl.create_standalone_context()
        print(c.info['GL_RENDERER'],flush=True)
        self.textures=[]
        def texture(path,slot):
            pic=Image.open(path).convert('RGB')
            a=c.texture(pic.size,3,pic.tobytes())
            a.build_mipmaps()
            a.repeat_x=a.repeat_y=False
            a.use(slot)
            self.textures.append(a)
        texture(SRC/'lane.png',0)
        texture(SRC/'shop.png',1)
        for i,b in enumerate(self.person.images):texture(BytesIO(b),i+2)
        self.random=c.texture((512,512),1,np.random.default_rng(387).integers(0,256,(512,512),dtype='u1'))
        self.random.use(5)
        self.depth=c.depth_texture((1024,1024))
        self.depth.compare_func=''
        self.depth.repeat_x=self.depth.repeat_y=False
        self.map=c.framebuffer(depth_attachment=self.depth)
        def full(name):
            p=c.program(vertex_shader=QUAD,fragment_shader=load(name))
            return p,c.vertex_array(p,[])
        self.street,self.room=full('street.frag')
        self.grade,self.finish=full('grade.frag')
        self.actor=c.program(vertex_shader=load('actor.vert'),fragment_shader=load('actor.frag'))
        self.caster=c.program(vertex_shader=load('actor.vert'),fragment_shader='#version 330\nvoid main(){}')
        self.vbo=c.buffer(self.person.vertices)
        self.ibo=c.buffer(self.person.triangles)
        def subject(prg):
            return c.vertex_array(prg,[(self.vbo,'3f 3f 2f 3f 4f 4f 1f','position','normal','uv','tint','indices','weights','kind')],self.ibo,skip_errors=True)
        self.figure=subject(self.actor)
        self.silhouette=subject(self.caster)
        def make_buffer(w,h):
            col=c.texture((w,h),4,dtype='f2')
            col.repeat_x=col.repeat_y=False
            return c.framebuffer([col],c.depth_renderbuffer((w,h)))
        self.world=make_buffer(self.w,self.h)
        self.reflection=make_buffer(self.w//2,self.h//2)
        self.screen=c.simple_framebuffer((self.w,self.h),components=4)
        uniforms(self.actor,albedo=3,bump=4,rough=2,skyline=0,shadowMap=6)
        uniforms(self.street,randomMap=5,mirror=7,shadowMap=6)
        uniforms(self.grade,image=8,px=(1/self.w,1/self.h))
        self.begin=monotonic()

    def frame(self,t,index):
        q=blocking(t,self.person)
        c=self.c
        c.enable(gl.DEPTH_TEST)
        self.map.use()
        self.map.clear()
        uniforms(self.caster,bones=q['bones'],camera=q['light'])
        self.silhouette.render()
        self.depth.use(6)
        self.reflection.use()
        self.reflection.clear(0.,0.,0.,0.)
        uniforms(self.actor,**dict(q,camera=q['camera']@np.diag([1.,-1.,1.,1.]),eye=q['eye']*V(1,-1,1)))
        self.figure.render()
        self.reflection.color_attachments[0].build_mipmaps(max_level=5)
        self.reflection.color_attachments[0].use(7)
        self.world.use()
        self.world.clear()
        c.disable(gl.DEPTH_TEST)
        uniforms(self.street,**q,plate=0 if q['lane'] else 1)
        self.room.render(vertices=3)
        c.enable(gl.DEPTH_TEST)
        uniforms(self.actor,**q)
        self.figure.render()
        c.disable(gl.DEPTH_TEST)
        self.world.color_attachments[0].build_mipmaps(max_level=7)
        self.world.color_attachments[0].use(8)
        self.screen.use()
        uniforms(self.grade,t=t)
        self.finish.render(vertices=3)
        return np.frombuffer(self.screen.read(components=3,alignment=1),dtype='u1').reshape(self.h,self.w,3)

    def progress(self,i):
        print('Frame',i,'elapsed',round(monotonic()-self.begin,1),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('output',type=Path)
    ap.add_argument('--stills',nargs='+',type=float)
    ap.add_argument('--width',type=int,default=1920)
    ap.add_argument('--fps',type=int,default=FPS)
    ap.add_argument('--cols',type=int,default=3)
    ap.add_argument('--samples',type=int,default=2)
    a=ap.parse_args()
    scene=Scene(a.width)
    if a.stills:
        n=min(a.cols,len(a.stills))
        im=Image.new('RGB',(n*scene.w,((len(a.stills)+n-1)//n)*scene.h))
        for j,t in enumerate(a.stills):
            pic=Image.fromarray(scene.frame(t,round(t*a.fps)))
            if len(a.stills)>1:
                ImageDraw.Draw(pic).text((5,5),str(t),fill='white',stroke_fill='black',stroke_width=1)
            im.paste(pic,(j%n*scene.w,j//n*scene.h))
        im.save(a.output)
    else:
        from soundtrack import finish
        folder=CACHE/a.output.stem
        folder.mkdir(parents=True,exist_ok=True)
        picture=folder/'picture.mp4'
        stage.render(scene.frame,picture,10,scene.w,scene.h,a.fps,crf=16,threads=3,check=scene.progress,
                     samples=a.samples,shutter=.57,
                     cuts=[round(s*a.fps) for s in CUTS])
        finished=folder/'master.mp4'
        finish(folder,picture,finished,a.fps,RATE)
        a.output.parent.mkdir(exist_ok=True,parents=True)
        # Create in the destination so the local user inherits read access on Windows.
        with finished.open('rb') as src,a.output.open('xb') as dst:
            shutil.copyfileobj(src,dst)
