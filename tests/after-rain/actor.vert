#version 330
in vec3 position,normal,tint;
in vec2 uv;
in vec4 indices,weights;
in float kind;
uniform mat4 bones[100],camera;
out vec3 P,N,paint;
out vec2 st;
flat out int material;
void main(){
    mat4 pose=bones[int(indices.x)]*weights.x+bones[int(indices.y)]*weights.y+
              bones[int(indices.z)]*weights.z+bones[int(indices.w)]*weights.w;
    P=(pose*vec4(position,1.)).xyz;
    N=normalize(mat3(pose)*normal);
    paint=tint;
    st=kind==3.?vec2(.5+position.x/7.05,.5-position.y/14.95):uv;
    material=int(kind);
    gl_Position=camera*vec4(P,1.);
}
