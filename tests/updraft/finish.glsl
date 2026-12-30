#version 330
in vec2 uv;
out vec4 result;
uniform sampler2D plate;
uniform sampler2D lettering;
uniform float time;
uniform vec2 pixel;
uniform vec3 solar;
uniform float exposure;
float noise(vec2 x){
    return fract(52.982*fract(dot(x,vec2(.06711056,.00583715))));
}
vec3 sampleAt(vec2 p,float lod){
    return textureLod(plate,p,lod).rgb;
}
float luma(vec3 v){return dot(v,vec3(.299,.587,.114));}
vec3 edgeFilter(vec2 p){
    vec3 mid=sampleAt(p,0.);
    vec2 delta=.75*pixel;
    float a=luma(sampleAt(p-delta,0.));
    float b=luma(sampleAt(p+vec2(delta.x,-delta.y),0.));
    float c=luma(sampleAt(p+vec2(-delta.x,delta.y),0.));
    float d=luma(sampleAt(p+delta,0.));
    float lo=min(min(a,b),min(c,d)),hi=max(max(a,b),max(c,d));
    if(hi-lo<.084)return mid;
    vec2 axis=vec2(c+d-a-b,a+c-b-d);
    axis=clamp(axis/(min(abs(axis.x),abs(axis.y))+.041),vec2(-4.),vec2(4.))*pixel;
    vec3 near=(sampleAt(p-.16*axis,0.)+sampleAt(p+.16*axis,0.))*.5;
    vec3 avg=.5*near+.25*(sampleAt(p-.5*axis,0.)+sampleAt(p+.5*axis,0.));
    return mix(mid,luma(avg)<lo||luma(avg)>hi?near:avg,.82);
}
void main(){
    vec2 p=vec2(uv.x,1.-uv.y);
    vec2 q=2.*p-1.;
    vec3 c=edgeFilter(p);
    vec3 glow=vec3(0.);
    for(int i=1;i<=6;i++){
        float w=float(i);
        vec2 o=pixel*exp2(w)*.61;
        vec3 b=(sampleAt(p+o,w)+sampleAt(p-o,w)+sampleAt(p+vec2(o.x,-o.y),w)+sampleAt(p+vec2(-o.x,o.y),w))*.25;
        glow+=max(vec3(0.),b-.49)*.068;
        if(i==1)c+=.092*(c-b);
    }
    c+=glow;
    vec2 flare=(q-solar.xy)*vec2(1.77,1);
    if(solar.z>0.){
        float f=max(0.,1.-length(solar.xy)*.55);
        c+=vec3(.33,.125,.061)*exp(-abs(flare.y)*63.-abs(flare.x)*1.58)*f;
        c+=vec3(.103,.13,.19)*exp(-length(q+.69*solar.xy)*9.)*f;
    }
    c*=1.03-.112*dot(q,q);
    c=(c-.37)*1.094+.36;
    c=mix(vec3(.022,.035,.079),c,.979);
    c=min(c,vec3(.825))+.175*(1.-exp(-max(c-.825,0.)*5.72));
    c+=.022*(noise(gl_FragCoord.xy+floor(time*60.))-.5);
    if(time>17.45){
        float k=smoothstep(17.45,18.38,time);
        vec2 at=(uv-vec2(.50,.285))*vec2(1.83,3.60)/(1.+.12*pow(1.-k,3.))+.5;
        float a=texture(lettering,at).r;
        float wipe=smoothstep(at.x*.46,at.x*.46+.48,k);
        c=mix(c,vec3(.05,.079,.158),a*wipe);
    }
    result=vec4(c*exposure,1.);
}
