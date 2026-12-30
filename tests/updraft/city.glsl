#version 330
in vec3 P,N;
in vec2 tex;
flat in vec2 part;
uniform vec3 sun,eye;
uniform float time;
out vec4 color;

float hash(vec2 p){
    vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float band(float v,float w){
    float aa=max(.001,fwidth(v)*.51);
    float a=1.-smoothstep(w-aa,w+aa,abs(fract(v+.5)-.5));
    return mix(a,2.*w,smoothstep(.32,1.,aa));
}
void main(){
    vec3 n=normalize(N);
    vec3 v=normalize(eye-P);
    float dist=length(eye-P);
    float sunlit=clamp(.5+.5*dot(n,sun),0.,1.);
    float edge=pow(1.-clamp(abs(dot(n,v)),0.,1.),4.);
    float r=part.y;
    int mat=int(part.x);
    vec3 ref=reflect(-v,n);
    float f=dot(sun,ref);
    float soft=pow(max(0.,f),9.);
    float shine=pow(max(0.,f),100.);
    vec3 c;
    vec3 warm=vec3(1.,.52,.23);
    vec3 glow=vec3(1.48,1.01,.51);
    if(mat<5){
        vec3 blue=mat==0?vec3(.085,.139,.23):mat==1?vec3(.056,.11,.20):mat==2?vec3(.125,.221,.327):mat==3?vec3(.23,.22,.32):vec3(.33,.14,.157);
        c=blue+vec3(.14,.125,.105)*sunlit+vec3(.105,.117,.14)*clamp(ref.y+.2,0.,1.);
        c+=vec3(.25,.235,.25)*edge;
        c+=warm*(soft*.51+shine*.58);
        vec2 grid=tex/vec2(2.45+fract(r)*.89,3.75);
        vec2 id=floor(grid);
        float lit=hash(id+r);
        float rnd=hash(vec2(id.y,r));
        float night=step(.82-.26*step(.88,rnd),lit);
        float mask=1.-max(band(grid.x,.071),band(grid.y,.179));
        float aliasing=smoothstep(.34,1.4,length(fwidth(grid)));
        vec3 window=mix(glow,vec3(.44,.85,1.13),step(.67,hash(id*2.+r)));
        float emission=mix(night*(.48+.22*rnd),.095,aliasing);
        c+=mask*window*emission;
        c+=.048*(rnd-.5)*(1.-aliasing);
        c*=.7+.30*mask;
        if(mat==2)c+=vec3(.37,.36,.35)*band(grid.x*.333,.028);
        if(mat==3)c+=vec3(.24,.205,.18)*band(grid.x,.11);
        c+=.06*band(grid.y*.125,.012);
    }else if(mat==5){
        c=mix(vec3(.185,.183,.29),vec3(.99,.64,.45),pow(sunlit,2.))+.12*edge;
        c*=.91+band(P.y*.31,.465)*.09;
    }else if(mat==6){
        // Ruby glass with a triangular steel lattice on the observation decks.
        c=mix(vec3(.27,.04,.14),vec3(.98,.22,.24),sunlit);
        c+=vec3(.42,.22,.36)*(.3+edge*.8+max(0.,ref.y)*.45);
        c+=glow*(soft*.5+shine*1.15);
        float x=atan(P.z+91.,P.x+222.)*9.5493;
        float y=P.y*.32;
        float lattice=max(band(x+y*.5,.038),max(band(x-y*.5,.038),band(y,.042)));
        c=mix(c,vec3(1.,.74,.65),.6*lattice);
        c+=.32*glow*band(x+y*.5,.065)*band(y,.09);
    }else if(mat==7)c=glow;
    else if(mat==8)c=vec3(.91,.18,.145);
    else if(mat==9)c=vec3(2.,.09,.03)*(.98+.63*sin(5.*time));
    else if(mat==11 && n.y>.8){
        vec2 g=(P.xz+vec2(41,0))/vec2(82,97);
        float street=max(band(g.x,.076),band(g.y,.058));
        float curb=max(band(g.x,.089),band(g.y,.070))-street;
        c=mix(vec3(.124,.12,.204),vec3(.045,.051,.128),street);
        c+=glow*curb*.55+street*glow*max(band(g.x,.006),band(g.y,.005))*.7;
        c+=glow*band(P.z/48.,.033)*step(-31.,P.z)*step(P.z,6.);
    }else c=mix(vec3(.05,.075,.154),vec3(.28,.205,.235),sunlit);
    vec3 haze=mix(vec3(.725,.54,.66),vec3(1.,.63,.42),pow(max(0.,dot(-v,sun)),7.));
    float level=1.-exp(-max(0.,dist-35.)*(.00059+.00039*exp(-max(0.,P.y)*.007)));
    vec3 farFog=mix(vec3(.99,.58,.54),vec3(1.21,.82,.52),pow(max(dot(-v,sun),0.),5.));
    c=mix(mix(c,haze,level),farFog,smoothstep(1470.,3930.,dist));
    c+=vec3(.94,.43,.19)*pow(max(0.,dot(-v,sun)),32.)*.33;
    color=vec4(c,1.);
}
