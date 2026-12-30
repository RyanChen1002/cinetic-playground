#version 330
in vec3 position,norm,info;
in vec2 coord;
out vec3 P,N;
out vec2 tex;
out vec3 armorPoint;
flat out float segment;
flat out vec2 part;
uniform mat4 camera;
uniform mat4 bones[12];
uniform bool suit;
void main(){
    mat4 pose=bones[int(info.z)];
    P=suit?(pose*vec4(position,1.)).xyz:position;
    N=suit?mat3(pose)*norm:norm;
    tex=coord;
    armorPoint=position;
    segment=info.z;
    part=info.xy;
    gl_Position=camera*vec4(P,1.);
}
