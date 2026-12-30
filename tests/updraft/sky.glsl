#version 330
in vec2 uv;
out vec4 outputColor;
uniform mat3 lens;
uniform mat4 camera;
uniform vec3 eye, sun;
uniform float time;
uniform bool water;
uniform sampler2D noiseMap, mirror;

float noise(vec2 p){return texture(noiseMap,p/512.).r;}
float cloud(vec2 p){
    mat2 turn=mat2(1.68,1.13,-1.13,1.68);
    float n=0.;
    float k=.51;
    for(int i=0;i<7;i++){
        n+=noise(p)*k;
        p=turn*p+vec2(3.7,11.3);
        k*=.51;
    }
    return n;
}
vec3 sky(vec3 v){
    float h=max(v.y,0.);
    float d=length(sun-v);
    float towards=clamp(dot(v,sun),0.,1.);
    float g=pow(towards,5.);
    vec3 horizon=mix(vec3(.99,.58,.54),vec3(1.21,.82,.52),g);
    vec3 blue=mix(vec3(.46,.47,.72),vec3(.085,.21,.405),smoothstep(.08,.85,h));
    vec3 c=mix(horizon,blue,1.-exp(-h*4.1));
    c+=vec3(.74,.38,.08)*exp(-d*4.);
    // Two different heights of billowing clouds, each with a sunlit lip.
    if(v.y>-.04){
        for(int k=0;k<2;k++){
            float ground=k==0?.055:.14;
            vec2 p=v.xz/(max(.002,v.y+ground));
            p*=k==0?vec2(3.2,5.7):vec2(2.0,3.6);
            p+=vec2(9.*k+time*.041,23.*k);
            float n=cloud(p);
            float mask=smoothstep(.485,.545,n)*smoothstep(-.02,.1,h);
            float light=cloud(p-vec2(.033,-.1)*(k==0?1.:2.));
            float thickness=smoothstep(.50,.73,n+.32*(light-n));
            vec3 shade=mix(vec3(.85,.45,.51),vec3(.265,.305,.555),smoothstep(.02,.67,h));
            vec3 edge=mix(vec3(1.,.62,.51),vec3(1.36,1.04,.64),g);
            vec3 cotton=mix(edge,shade,clamp(thickness*1.14-2.7*(n-light),.0,1.));
            cotton+=g*vec3(1.,.50,.10)*(.4-thickness*.25);
            c=mix(c,cotton,mask*(k==0?.55:.91)*smoothstep(.035,.17,d));
        }
    }
    c+=vec3(1.,.75,.39)*(.7*exp(-d*11.)+.37*exp(-d*3.));
    c+=vec3(1.6,1.55,1.35)*(1.-smoothstep(.046,.048,d));
    return c;
}

void main(){
    vec3 v=normalize(lens*vec3(uv*2.-1.,1.));
    if(!water){
        outputColor=vec4(sky(v),1.);
        return;
    }
    if(v.y>-.00001) discard;
    float t=-eye.y/v.y;
    vec3 p=eye+v*t;
    if(p.z<4.||p.z>798.||t>5500.)discard;
    vec4 screen=camera*vec4(p,1.);
    gl_FragDepth=.5+.5*screen.z/screen.w;
    vec2 w=p.xz*vec2(.7,2.7);
    float ripple=noise(w+vec2(time,1.4*time))*.55+noise(.29*w+time*.64)*.3+noise(w*2.61-time*2.)*.15;
    float crest=ripple-.5;
    vec2 offset=vec2((noise(w*.43)-.5)*.032,crest*.24)*mix(.36,1.,smoothstep(2.,35.,t));
    vec3 refl=texture(mirror,clamp(uv+offset,vec2(.001),vec2(.999))).rgb;
    vec3 c=mix(vec3(.085,.20,.31),refl, .78+.19*v.y);
    c+=vec3(.14,.2,.27)*crest;
    float streak=length(normalize(v.xz)-normalize(sun.xz));
    float strength=exp(-streak*4.);
    c+=vec3(1.,.55,.2)*strength*(.32+2.7*smoothstep(.11,.18,crest));
    c+=vec3(.65,.65,.75)*smoothstep(.275,.35,crest);
    vec3 haze=mix(vec3(.99,.58,.54),vec3(1.21,.82,.52),pow(max(dot(v,sun),0.),5.));
    outputColor=vec4(mix(c,haze,smoothstep(953.,2930.,t)),1.);
}
