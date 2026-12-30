#version 330
in vec3 point;
in vec4 coords;
out vec4 st;
out float depth;
uniform mat4 camera;
void main(){
    gl_Position=camera*vec4(point,1.);
    st=coords;
    depth=gl_Position.w;
}
