"""Render Updraft with Cinetic Studio and OpenGL 3.3."""
from pathlib import Path
import sys, time, argparse
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parents[1]/'agent/skills/cinetic-studio/scripts'))
import stage
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import moderngl as gl
from geometry import V, unit, transform
from flight import CUTS, blocking, path, tangent
from pilot import pilot,pose
from pudong import skyline
from exhaust import effects
from titles import card
from mix import mix

QUAD="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,1.,1.);
}
"""

def shader(name):
    return (BASE/name).read_text(encoding='utf8')

def uniform(p,**kwargs):
    for name,x in kwargs.items():
        if name not in p: continue
        if isinstance(x,np.ndarray):
            p[name].write((x.swapaxes(-1,-2) if x.ndim>1 else x).astype('f4').tobytes())
        else: p[name].value=x

def projection(lens,eye):
    near,far=.065,6700
    m=np.array([[1.,0,0,0],[0,1,0,0],[0,0,(far+near)/(far-near),-2*near*far/(far-near)],[0,0,1.,0]])
    inv=np.linalg.inv(lens)
    return m@transform(-inv@eye,inv)

class Film:
    def __init__(self,width):
        self.w,self.h=width,width*9//16
        c=self.ctx=gl.create_standalone_context(require=330)
        print('Rendering on',c.info['GL_RENDERER'],flush=True)
        self.sun=unit(V(-.45,.252,-1))
        def quad(name):
            prg=c.program(vertex_shader=QUAD,fragment_shader=shader(name+'.glsl'))
            return prg,c.vertex_array(prg,[])
        def mesh(name,data):
            prg=c.program(vertex_shader=shader('mesh.vert'),fragment_shader=shader(name+'.glsl'))
            buf=c.buffer(data)
            vao=c.vertex_array(prg,[(buf,'3f 3f 2f 3f','position','norm','coord','info')],skip_errors=True)
            return prg,vao
        self.sky,self.screen=quad('sky')
        self.shutter,self.camera_pass=quad('shutter')
        self.post,self.finish=quad('finish')
        self.city,self.buildings=mesh('city',skyline())
        self.suit,self.model=mesh('pilot',pilot())
        self.jet=c.program(vertex_shader=shader('jet.vert'),fragment_shader=shader('jet.glsl'))
        self.exhaust=c.buffer(reserve=1024*1024,dynamic=True)
        self.jets=c.vertex_array(self.jet,[(self.exhaust,'3f 4f','point','coords')])
        def fb(w,h,typ):
            tex=c.texture((w,h),4,dtype=typ)
            tex.repeat_x=tex.repeat_y=False
            return c.framebuffer([tex],c.depth_renderbuffer((w,h)))
        self.mirror=fb(self.w//2,self.h//2,'f1')
        self.depth=c.depth_texture((self.w,self.h))
        self.depth.compare_func=''
        self.depth.filter=(gl.NEAREST,gl.NEAREST)
        self.back=c.framebuffer([c.texture((self.w,self.h),4,dtype='f2')],self.depth)
        self.back.color_attachments[0].repeat_x=self.back.color_attachments[0].repeat_y=False
        self.plate=fb(self.w,self.h,'f2')
        self.output=c.simple_framebuffer((self.w,self.h),components=4)
        self.noise=c.texture((512,512),1,np.random.default_rng(227).integers(0,256,(512,512),dtype='u1'))
        self.noise.build_mipmaps()
        self.noise.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.noise.use(1)
        uniform(self.sky,mirror=2,noiseMap=1)
        uniform(self.shutter,city=3,depthMap=4,pixel=(1/self.w,1/self.h))
        title=card()
        self.title=c.texture(title.shape[::-1],1,title)
        self.title.repeat_x=self.title.repeat_y=False
        self.title.build_mipmaps()
        self.title.use(5)
        uniform(self.post,plate=0,lettering=5,pixel=(1/self.w,1/self.h))
        self.created=time.perf_counter()

    def scene(self,t,frame):
        c=self.ctx
        t=min(t,19.)
        i,u,eye,lens,root,controls=blocking(t)
        camera=projection(lens,eye)
        sun=unit(V(-.704,.168,-1)) if i==6 else self.sun
        params=dict(sun=sun, time=float(t),eye=eye,camera=camera,lens=lens)
        def backdrop(target,water,**kw):
            target.use()
            target.clear()
            c.disable(gl.DEPTH_TEST|gl.BLEND)
            uniform(self.sky,**kw,water=False)
            self.screen.render(vertices=3)
            c.enable(gl.DEPTH_TEST)
            uniform(self.city,**kw,suit=False)
            self.buildings.render()
            if water:
                self.mirror.color_attachments[0].use(2)
                uniform(self.sky,water=True)
                self.screen.render(vertices=3)
        water=min(lens[1,2]-abs(lens[1,0])-abs(lens[1,1]),0)<0
        if water:
            flip=V(1,-1,1)
            backdrop(self.mirror,False,**dict(params,eye=eye*flip,lens=lens*flip[:,None],camera=camera@np.diag([1,-1,1,1])))
        backdrop(self.back,water,**params)
        self.plate.use()
        self.plate.clear()
        scene_tex=self.back.color_attachments[0]
        scene_tex.build_mipmaps(max_level=4)
        scene_tex.use(3)
        self.depth.use(4)
        c.depth_func='<='
        prev=blocking(max(CUTS[i],t-.0075))
        previous=projection(prev[3],prev[2])@np.linalg.inv(camera)
        aperture=(.8,.39,1.55,.81,.6,1.,.12)[i]*self.w/1920
        uniform(self.shutter,previous=previous,aperture=aperture)
        self.camera_pass.render(vertices=3)
        c.depth_func='<'
        rig=pose(t,root,*controls)
        uniform(self.suit,**params,suit=True,bones=np.array(rig),body=root)
        self.model.render()
        fx=effects(t,i,u,eye,lens,rig)
        self.exhaust.write(fx)
        uniform(self.jet,**params)
        c.enable(gl.BLEND)
        c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        self.plate.depth_mask=False
        self.jets.render(vertices=len(fx))
        self.plate.depth_mask=True
        c.disable(gl.BLEND|gl.DEPTH_TEST)
        tex=self.plate.color_attachments[0]
        tex.build_mipmaps(max_level=7)
        tex.use(0)
        self.output.use()
        solar=np.linalg.solve(lens,sun)
        solar[:2]/=max(.001,solar[2])
        lift=sum(np.exp(-((t-hit)/.093)**2)*level for hit,level in [(1.39,.047),(10.51,.193),(16.48,.14)])
        uniform(self.post,time=float(t),solar=solar,exposure=float(1+lift))
        self.finish.render(vertices=3)
        return np.frombuffer(self.output.read(components=3,alignment=1),dtype='u1').reshape(self.h,self.w,3)

    def progress(self,f):
        print('Frame',f,round(time.perf_counter()-self.created,1),'sec',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('file',type=Path)
    ap.add_argument('--width',type=int,default=1920)
    ap.add_argument('--fps',type=int,default=60)
    ap.add_argument('--stills',nargs='+',type=float)
    ap.add_argument('--columns',type=int,default=3)
    args=ap.parse_args()
    film=Film(args.width)
    if args.stills:
        cols=min(args.columns,len(args.stills))
        sheet=Image.new('RGB',(cols*film.w,film.h*((len(args.stills)+cols-1)//cols)))
        for n,t in enumerate(args.stills):
            im=Image.fromarray(film.scene(t,round(t*args.fps)))
            if len(args.stills)>1:
                ImageDraw.Draw(im).text((6,5),f'{t:g}s',fill='white',stroke_width=2,stroke_fill='black')
            sheet.paste(im,((n%cols)*film.w,(n//cols)*film.h))
        sheet.save(args.file)
        film.progress(len(args.stills))
    else:
        args.file.parent.mkdir(parents=True,exist_ok=True)
        intermediate=BASE.parent/'out'/args.file.stem
        intermediate.mkdir(exist_ok=True,parents=True)
        picture=intermediate/'Picture.mp4'
        stage.render(film.scene,picture,20,film.w,film.h,args.fps,threads=3,crf=17,check=film.progress,
                     cuts=[round(t*args.fps) for t in CUTS])
        master=intermediate/'master.mp4'
        mix(picture,master,args.fps,intermediate/'cues.json')
        # A new file inherits the player's permissions on Windows.
        import shutil
        with master.open('rb') as src,args.file.open('xb') as dst:
            shutil.copyfileobj(src,dst)
