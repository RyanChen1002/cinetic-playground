#version 330
in vec2 uv;
out vec4 frag;
uniform mat3 lens;
uniform mat4 light;
uniform vec3 eye,leftFoot,rightFoot,base,key;
uniform sampler2D plate,mirror,shadowMap,randomMap;
uniform float t,focus,aperture;
uniform bool lane;
float noise(vec2 p){return textureLod(randomMap,p/512.,0.).r;}
float puddles(vec2 p){
    float y=noise(p*vec2(31.,57.))*.31+noise(p*vec2(5.,19.))*.47+noise(p*1.6)*.22;
    return y-.5;
}
float drops(vec2 p,float speed){
    vec2 g=floor(p);
    float id=textureLod(randomMap,(g+.5)/512.,0.).x;
    float k=fract(t*speed+id*13.);
    vec2 v=fract(p)-.5+.44*(vec2(fract(id*7.),fract(id*11.))-.5);
    float d=length(v)-.26*k;
    return exp(-d*d*1450.)*(1.-k)*sin(d*113.);
}
float shade(vec3 p){
    vec3 q=(light*vec4(p,1.)).xyz*.5+.5;
    if(max(abs(q.x-.5),abs(q.y-.5))>.485)return 0.;
    float s=0.;
    for(int i=0;i<14;i++){
        float k=float(i)*2.4;
        vec2 off=vec2(cos(k),sin(k))*sqrt(float(i))*.004;
        s+=smoothstep(.001,.007,q.z-texture(shadowMap,q.xy+off).x);
    }
    return s/14.;
}
float contact(vec3 p,vec3 foot){
    vec2 d=p.xz-foot.xz;
    d*=lane?vec2(1.8,.82):vec2(.82,1.8);
    float r=length(d);
    return .74*exp(-r*r*61.-max(foot.y,0.)*34.)+.27*exp(-r*r*9.);
}
vec3 lensSample(vec2 p,float blur){
    p=1.-abs(mod(p,2.)-1.);
    float level=clamp(log2(max(1.,blur*.48)),0.,4.);
    vec3 col=vec3(0.);
    for(int j=0;j<13;j++){
        float phi=2.39996*float(j);
        vec2 offset=vec2(cos(phi),sin(phi))*sqrt(float(j)/13.)*blur/vec2(1672,941);
        vec3 s=textureLod(plate,p+offset,level).rgb;
        col+=s*s;
    }
    return sqrt(col/13.);
}
void main(){
    vec3 ray=lens*vec3(uv*2.-1.,1.);
    // Intersection with vintage shopfronts, curb, roadway and a skyline at infinity.
    float wall=lane?min((-72.-eye.z)/ray.z,(sign(ray.x)*3.89-eye.x)/ray.x):(-8.50-eye.z)/ray.z;
    float ground=ray.y<0.?-eye.y/ray.y:1e4;
    float pavement=ray.y<0.?(.13-eye.y)/ray.y:1e4;
    vec3 g=eye+ground*ray;
    bool sidewalk=lane?abs(g.x)>3.19:g.z< -6.96;
    float depth=min(wall,sidewalk?pavement:ground);
    bool street=!sidewalk && ground<wall;
    if(sidewalk && pavement<wall){
        vec3 v=eye+pavement*ray;
        if(lane?abs(v.x)<3.19:v.z> -6.96)
            depth=lane?(sign(g.x)*3.19-eye.x)/ray.x:(-6.96-eye.z)/ray.z;
    }
    vec3 p=eye+ray*depth;
    vec2 origin=lane?vec2(855,499):vec2(836,473);
    float focal=lane?1310.:1370.;
    vec2 at=(origin+focal*vec2(p.x,(lane?1.42:1.49)-p.y)/(-p.z))/vec2(1672,941);
    if(!lane && street && at.y>.936) at.y=.936+.062*(1.-exp(-16.*(at.y-.936)));
    float blur=clamp(aperture*abs(1.-focus/max(.1,depth)),.38,22.);
    vec3 col=lensSample(at,blur);
    if(!lane){
        // Steam coming from the stockpot behind the shop window.
        vec2 v=at-vec2(.557,.51);
        float steam=noise(v*vec2(135,64)+vec2(sin(t),t*1.6))*.6+noise(v*vec2(39,45)+t*.69)*.4;
        col+=vec3(.91,.73,.51)*smoothstep(.22,.88,steam)*exp(-pow(abs(v.x+.009*sin(t+v.y*29.))*41.,2.)-pow(abs(v.y+.07)*10.,2.))*.143;
    }
    if(street){
        vec2 w=p.xz;
        float ring=drops(w*1.8,1.03)+.72*drops(w*2.73+19.,1.39);
        float grit=puddles(w);
        col+=vec3(.051,.065,.083)*ring;
        vec2 ripple=vec2(grit*.011,grit*.045+ring*.025);
        vec4 r=textureLod(mirror,uv+ripple,1.35+abs(grit)*3.);
        float reflection=clamp(.57+.25*noise(w*vec2(1.2,2.9))-.67*abs(grit),0.,.83);
        col=col*(1.-reflection*r.a)+reflection*r.rgb*vec3(.59,.63,.72);
        float ao=contact(p,leftFoot)+contact(p,rightFoot);
        vec2 d=base.xz-p.xz;
        col*=1.-min(.91,ao+.24*exp(-dot(d,d)*1.9));
        col*=1.-.27*shade(p);
    }
    frag=vec4(col,1.);
}
