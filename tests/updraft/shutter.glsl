#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D city,depthMap;
uniform mat4 previous;
uniform float aperture;
uniform vec2 pixel;
void main(){
    // Reproject the background across one partial shutter. The foreground rig
    // is exposed separately to hold focus on the face through rapid turns.
    float z=texture(depthMap,uv).r;
    vec4 prev=previous*vec4(uv*2.-1.,2.*z-1.,1.);
    vec2 velocity=.5*(prev.xy/prev.w+1.)-uv;
    velocity*=min(1.,.047/max(.00001,length(velocity)));
    float lod=clamp(log2(1.+length(velocity/pixel)/12.+aperture),0.,3.0);
    vec3 blur=vec3(0.);
    vec2 b=vec2(.48,.83)*pixel*aperture;
    for(int i=-5;i<=5;i++){
        blur+=textureLod(city,uv+velocity*float(i)*.1+b,lod).rgb;
        b=mat2(-.737,.675,-.675,-.737)*b;
    }
    color=vec4(blur/11.,1.);
    gl_FragDepth=z;
}
