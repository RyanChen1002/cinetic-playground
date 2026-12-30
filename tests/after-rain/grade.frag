#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform float t;
uniform vec2 px;
float grain(vec2 x){
    return fract(52.982*fract(dot(x,vec2(.06711056,.00583715))));
}
void main(){
    vec2 p=vec2(uv.x,1.-uv.y);
    vec2 q=p-.5;
    vec3 c=textureLod(image,p,0.).rgb;
    vec3 nearBlur=(textureLod(image,p+px*.55,0.).rgb+textureLod(image,p-px*.55,0.).rgb+
              textureLod(image,p+vec2(px.x,-px.y)*.55,0.).rgb+textureLod(image,p+vec2(-px.x,px.y)*.55,0.).rgb)*.25;
    c=mix(c,nearBlur,.714);
    vec3 bloom=vec3(0.);
    for(int i=2;i<7;i++){
        float lod=float(i);
        vec2 o=px*exp2(lod)*.66;
        vec3 b=(textureLod(image,p+o,lod).rgb+textureLod(image,p-o,lod).rgb+
              textureLod(image,p+vec2(o.x,-o.y),lod).rgb+textureLod(image,p+vec2(-o.x,o.y),lod).rgb)*.25;
        bloom+=max(b-vec3(.47),vec3(0.))*.135;
    }
    c+=bloom*vec3(1.,.68,.50);
    c+=.065*max(textureLod(image,p,5.).rgb-vec3(.21),0.)*vec3(1.,.59,.44);
    c*=1.04-.50*dot(q,q);
    c=(c-.21)*1.066+.21;
    c=c*.966+vec3(.034,.042,.054);
    c=min(c,vec3(.80))+.20*(1.-exp(-max(c-.8,0.)*5.1));
    c+=.037*(grain(gl_FragCoord.xy+floor(t*59.))-.5);
    color=vec4(c,1.);
}
