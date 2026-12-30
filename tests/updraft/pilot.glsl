#version 330
in vec3 P,N;
in vec2 tex;
in vec3 armorPoint;
flat in float segment;
flat in vec2 part;
uniform vec3 sun,eye;
uniform mat4 body;
out vec4 color;
void main(){
    vec3 n=normalize(N);
    vec3 v=normalize(eye-P);
    vec3 r=reflect(-v,n);
    vec3 local=transpose(mat3(body))*(P-body[3].xyz);
    int id=int(part.x);
    float fres=pow(1.-max(0.,dot(v,n)),3.);
    float l=dot(n,sun);
    float sky=clamp(.5+.57*n.y,0.,1.);
    float warm=smoothstep(.03,.15,l);
    float edge=pow(max(0.,dot(sun,r)),16.);
    vec3 shell=id==1?vec3(.9,.92,.96):id==2?vec3(1.14,.34,.045):id==3?vec3(.26,.32,.42):id==8?vec3(1.,.073,.031):id==6?vec3(.096,.14,.212):vec3(.054,.081,.139);
    // Painted flight insignia, forearm and boot panel seams.
    vec3 q=armorPoint;
    int joint=int(segment);
    if(id==1 && (joint==2 || joint==4) && abs(q.z)>.077){
        vec2 r=(q.xy-vec2(.014,-.012))*18.;
        r.x-=.43*r.y;
        float crest=step(abs(r.y),.45)*step(abs(r.x),.54);
        if(crest>.5 && r.x<.46-.82*abs(r.y) && r.x>-.19-.82*abs(r.y))
            shell=vec3(.045,.085,.17);
    }
    if(id==1 && (joint==7 || joint==9 || joint==3 || joint==5)){
        float x=q.x-.28*q.y;
        float line=abs(x+((joint==7 || joint==9)?.319:.185));
        if(line<.0023||abs(line-.009)<.0016)shell*=.52;
    }
    if(id==1 && joint==0 && q.x>.2 && q.y<-.125){
        float chevron=q.x-.46*abs(q.z);
        if(chevron>.288&&chevron<.31)shell=vec3(.99,.295,.045);
        if(chevron>.278&&chevron<.283)shell=vec3(.15,.19,.33);
    }
    if(id==2 && joint>=10 && q.x<-.3 && q.x>-.35)shell=vec3(.94,.92,.91);
    vec3 shade=mix(vec3(.39,.43,.62),vec3(.79,.84,1.),sky);
    float ao=1.-.34*exp(-8.*length(local-vec3(.41,.038,.0)))-.32*exp(-7.*length(local-vec3(.19,.145,0.)));
    vec3 c=shell*(shade+vec3(.57,.36,.14)*warm)*ao;
    if(id==4){
        // Dark curved glass catches the skyline, the horizon and a moving sun.
        float x=atan(r.x,r.z);
        float floorline=fract(sin(floor(x*37.))*42.61)*.163-.07;
        float horizon=smoothstep(floorline-.004,floorline+.004,r.y);
        vec3 glass=mix(vec3(.028,.058,.109),vec3(.054,.161,.224),smoothstep(-.28,.03,r.y));
        c=mix(glass,mix(vec3(.20,.647,.71),vec3(.036,.155,.25),smoothstep(.018,.46,r.y)),horizon);
        c+=vec3(.84,.45,.22)*exp(-10.*abs(r.y-.094))*(.45+edge);
        c+=vec3(.15,.61,.85)*smoothstep(.8,.88,r.y);
        c+=vec3(.4,.7,.9)*pow(max(0.,r.y),35.);
        c+=vec3(.35,.74,.89)*fres;
        c+=vec3(.3,1.3,1.52)*(1.-smoothstep(.003,.007,abs(local.y-.084+.13*abs(local.z))))*smoothstep(.638,.68,local.x);
    }else if(id==5)c=vec3(.27,1.77,2.25);
    else if(id!=8){
        float spec=(.32+.68*step(.97,sin(6.*r.y+.32)))*smoothstep(.43,.5,r.y);
        c+=vec3(.29,.36,.5)*spec*(id==0?.13:.39);
        c+=vec3(.32,.43,.58)*fres*sky;
        c+=vec3(.15,.75,1.)*.38*exp(-6.*length(local-vec3(-.22,.24,.0)));
    }
    c+=vec3(1.,.57,.23)*(edge*.39+pow(max(0.,dot(sun,r)),145.)*1.38);
    c+=vec3(1.,.62,.34)*smoothstep(.47,.76,fres)*(.22+.84*smoothstep(-.32,.53,l));
    color=vec4(c,1.);
}
