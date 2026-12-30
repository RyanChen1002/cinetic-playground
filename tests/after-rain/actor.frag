#version 330
in vec3 P,N,paint;
in vec2 st;
flat in int material;
out vec4 frag;
uniform vec3 eye,key,phone;
uniform vec3 centers[15];
uniform mat4 light;
uniform float t;
uniform sampler2D albedo,bump,rough,skyline,shadowMap;
uniform bool lane;

float visibility(vec3 p) {
    vec3 q=(light*vec4(p,1.)).xyz*.5+.5;
    float s=0.;
    for(int i=0;i<12;i++){
        float k=float(i)*2.4;
        vec2 off=vec2(cos(k),sin(k))*sqrt(float(i))*.0017;
        s+=smoothstep(-.002,.0,texture(shadowMap,q.xy+off).x-q.z+.0018);
    }
    return s/12.;
}
vec3 tangentNormal(vec3 n){
    vec3 dp1=dFdx(P),dp2=dFdy(P);
    vec2 st1=dFdx(st),st2=dFdy(st);
    vec3 a=cross(dp2,n),b=cross(n,dp1);
    vec3 T=a*st1.x+b*st2.x, B=a*st1.y+b*st2.y;
    float f=inversesqrt(max(1e-25,max(dot(T,T),dot(B,B))));
    vec3 map=texture(bump,st).xyz*2.-1.;
    return normalize(n*map.z+f*.74*(map.x*T+map.y*B));
}
vec3 luminaire(vec3 n,vec3 v,vec3 L,vec3 lightColor,vec3 al,float gloss,float soft){
    vec3 l=normalize(L),h=normalize(v+l);
    float nv=max(dot(n,v),0.);
    float wrap=clamp((dot(n,l)+soft)/(1.+soft),0.,1.);
    float spec=pow(max(dot(n,h),0.),mix(11.,104.,gloss));
    float edge=pow(1.-nv,3.)*max(0.,dot(l,n)+.26);
    return lightColor*(al*wrap+(.007+.10*gloss*gloss)*spec+edge*(.021+.055*gloss));
}
float occlude(vec3 n,int a,int b,float r){
    vec3 l=centers[a]-P,d=centers[b]-centers[a];
    l+=d*clamp(-dot(l,d)/dot(d,d),0.,1.);
    float dist=max(.006,length(l));
    return clamp((dot(n,l)/dist+.38)*min(1.,r*r/(dist*dist)),0.,1.);
}
void main(){
    vec3 n=normalize(N);
    vec3 v=normalize(eye-P);
    vec3 al;
    float gloss=.61;
    if(material==0){
        vec3 tex=texture(albedo,st).rgb;
        al=pow(tex,vec3(2.17))*mix(vec3(1.),pow(paint,vec3(.59)),.73);
        gloss=clamp(1.-texture(rough,st).g,.045,.72);
        n=tangentNormal(n);
    }else if(material==3){
        vec2 loc=clamp(st,0.,1.);
        vec3 screen=texture(skyline,vec2(.562+(loc.x-.5)*.31,.05+loc.y*.89)).rgb;
        if(loc.y>.91 || loc.y<.09) screen=vec3(.025,.048,.062);
        float dotbutton=length((loc-vec2(.5,.948))*vec2(.49,1.));
        if(dotbutton<.019) screen=vec3(1.);
        frag=vec4(screen*.92+vec3(.017,.03,.05),1.);
        return;
    }else al=vec3(material==2?.19:material==1?.057:.012);
    float skin=smoothstep(.044,.18,al.r-al.b);
    float ao=clamp(P.y*8.+.48,0.,1.);
    float shadow=visibility(P+n*.003);
    vec3 L=key-P;
    float cover=occlude(n,0,1,.20)+occlude(n,1,2,.125)+occlude(n,3,4,.108)
        +occlude(n,5,6,.077)+occlude(n,6,7,.058)+occlude(n,8,9,.077)+occlude(n,9,10,.055)
        +occlude(n,11,12,.095)+occlude(n,13,14,.095);
    al*=mix(.56,1.,skin);
    vec3 c=al*mix(vec3(.032,.023,.018),vec3(.18,.254,.376),clamp(.40+.62*n.y,0.,1.))*ao;
    vec3 lamp=vec3(3.35,1.30,.37)*mix(.045,1.,shadow)*min(1.45,10./(dot(L,L)+1.));
    c+=luminaire(n,v,L,lamp,al,gloss,.12+skin*.28);
    vec3 fill=lane?vec3(3.7,2.8,-.7):vec3(3.3,1.9,.23);
    c+=luminaire(n,v,fill,vec3(.24,.41,.58),al,gloss,.072);
    vec3 red=lane?vec3(-3.,2.5,-7.):vec3(1.85,2.25,-7.5);
    c+=luminaire(n,v,red-P,vec3(1.38,.084,.031)*min(1.,6./dot(red-P,red-P)),al,gloss,.04);
    c+=luminaire(n,v,phone-P,vec3(.064,.183,.249)*(.13/(.048+dot(phone-P,phone-P))),al,gloss,.27);
    c*=exp(-.88*cover);
    float rim=pow(1.-max(0.,dot(n,v)),3.2);
    c+=vec3(.009,.017,.03)*rim*max(0.,n.y+.22);
    c+=vec3(.28,.13,.038)*rim*max(0.,dot(n,normalize(L))+.32)*shadow;
    c+=vec3(.008,.018,.028)*gloss*pow(max(0.,dot(n,normalize(v+normalize(fill)))),17.);
    c+=al*vec3(.022,.030,.053)*skin*(.45+.55*max(0.,n.y));
    c*=mix(.52,1.,smoothstep(.015,.09,P.y));
    frag=vec4(pow(max(c,vec3(0.)),vec3(.4545)),1.);
}
