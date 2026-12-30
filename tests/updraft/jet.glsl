#version 330
in vec4 st;
in float depth;
out vec4 color;
uniform float time;
void main(){
    float x=abs(st.x);
    float t=st.y;
    int kind=int(st.z+.5);
    vec3 ice=vec3(.14,.85,1.52);
    vec3 white=vec3(1.,.98,.88);
    vec3 c;
    if(kind==0){
        float wave=sin(t*29.-time*21.);
        c=(ice*1.43*exp(-4.*x*x)+white*2.4*exp(-13.*x*x))*pow(1.-t,.79)*(.97+.13*wave);
    }else if(kind==1){
        c=mix(ice,white,t)*exp(-5.*x*x)*pow(1.-t,1.61)*.61;
    }else if(kind==2){
        float d=length(vec2(x,t*2.-1.));
        c=(ice*.56+white*.19)*exp(-4.9*d)*(1.-smoothstep(.8,1.,d));
        c+=white*exp(-52.*d*d);
    }else if(kind==3){
        c=ice*exp(-abs(2.*t-1.)*4.5-x*3.9);
    }else if(kind==4){
        float w=(1.-t)*st.w;
        c=mix(vec3(1.3,1.8,2.),vec3(.04,.72,1.),smoothstep(.04,.28,x));
        color=vec4(c*w*exp(-6.*x*x),w*exp(-4.*x*x));
        return;
    }else if(kind==5)c=vec3(.82,.88,1.)*exp(-5.*x*x)*(1.-t)*smoothstep(.38,1.68,depth);
    else c=white*exp(-4.*x*x-6.*t*t)*.8*smoothstep(.61,2.13,depth);
    color=vec4(c*st.w*smoothstep(.27,1.,depth),0.);
}
