shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
/* The sky itself: its colours from the foot to overhead, warm round the sun and violet across from him, the sun, the moon, the stars, the galaxy, thin high clouds. The great clouds and the aurora stand before it (cloud.gdshader, aurora.gdshader). heaven.gd */
#include "res://shaders/light.gdshaderinc"
uniform vec3 top; uniform vec3 mid; uniform vec3 hor; uniform vec3 far; uniform vec4 glow; uniform vec3 cloud; uniform vec3 disc; uniform vec3 luna; uniform float moon=1.; uniform float stars=0.; uniform float galaxy=0.; uniform float high=.4; uniform float turn=0.; uniform float dim=1.; uniform vec4 iced;      // the ring round the sun or the moon when ice dust hangs in the air: the way to him, how strong
#include "res://shaders/bolt.gdshaderinc"
uniform sampler2D band : source_color, repeat_enable, filter_linear_mipmap; uniform sampler2D face : source_color, repeat_disable, filter_linear_mipmap;
varying vec3 vD;
void vertex(){ vD=VERTEX; vec4 p=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*VERTEX,1.); POSITION=vec4(p.xy,0.,p.w); }
float star(vec3 v,float k,float many,float size,out float hue){ vec3 q=v*k, i=floor(q); vec2 a=lots(i.xy+i.z*37.), b=lots(i.yz+i.x*53.+7.); hue=b.y; if(a.x>many) return 0.; vec3 c=i+.5+(vec3(a.y,b.x,fract(a.y*7.3+b.x*3.1))-.5)*.6; float d=length(q-c)/k, t=.65+.35*sin(w_time*(1.+2.5*b.x)+a.y*40.); return smoothstep(size,size*.15,d)*t; }
void fragment(){
  vec3 v=normalize(vD); float e=max(v.y,0.), lo=1.-smoothstep(0.,.46,e);
  vec3 c=mix(hor,mid,smoothstep(.0,.30,e)); c=mix(c,top,smoothstep(.16,.88,e));
  vec2 h=normalize(v.xz+vec2(1e-5)); float a=dot(h,normalize(disc.xz+vec2(1e-5)))*.5+.5;
  c=mix(c,far,(1.-a)*(1.-a)*lo*.75); c=mix(c,glow.rgb,pow(a,3.)*lo*lo*glow.a*.85);
  /* a breath of the brush in it */
  float br=textureLod(w_noise,vec2(atan(v.z,v.x)*.32,v.y*.9)+w_time*.0002,0.).r-.5; c*=1.+br*.10*smoothstep(0.,.2,e);
  float s=dot(v,disc), up=smoothstep(-.10,.02,disc.y)*dim; vec3 warm=glow.rgb*glow.a; float sp=max(s,0.);
  c+=(warm*(pow(sp,7.)*.16+pow(sp,48.)*.30+pow(sp,420.)*.9)+vec3(1.,.95,.8)*smoothstep(.99955,.99975,s)*5.)*up;
  if(stars>.01){ float k=smoothstep(.0,.25,v.y+.02)*stars;
    /* the galaxy goes round with the night */
    float ct=cos(turn), st=sin(turn); vec3 q=vec3(v.x*ct-v.z*st,v.y,v.x*st+v.z*ct); q=mat3(vec3(.80,.60,0.),vec3(-.52,.69,.50),vec3(.30,-.40,.866))*q; vec2 g=vec2(atan(q.z,q.x)/6.28318,clamp(asin(clamp(q.y,-1.,1.))/1.5+.5,0.,1.)); vec3 G=textureLod(band,g,0.).rgb; c+=G*galaxy*k*1.25;
    float u1,u2,u3; float z=star(q,150.,.10,.0030,u1)*.55+star(q,64.,.10,.0042,u2)*.95+star(q,24.,.06,.0064,u3)*1.8; float hue=u1; c+=mix(vec3(.75,.85,1.),vec3(1.,.86,.80),hue)*z*k*1.3; 
    float cr=star(q,24.,.06,.030,u3); c+=vec3(.55,.65,1.)*cr*cr*k*.10; }
  /* the moon, with her light round her */
  float m=dot(v,luna), rr=.021*moon; float mk=smoothstep(-.05,.10,luna.y)*max(stars,.0); if(mk>.01){ vec3 r=normalize(cross(vec3(0.,1.,0.),luna)), u=cross(luna,r); vec2 q=vec2(dot(v,r),dot(v,u))/rr; float ll=length(q);
    vec3 halo=mix(vec3(.55,.66,1.),vec3(.80,.62,1.),.35); c+=halo*mk*(pow(max(m,0.),12.)*.10+pow(max(m,0.),90./max(moon*.5,1.))*.16);
    if(m>0.&&ll<1.05){ vec4 f=texture(face,q*vec2(.47,-.47)+.5); float z=sqrt(max(0.,1.-ll*ll)); float li=smoothstep(-.35,.55,dot(vec3(q,z),normalize(vec3(.75,.35,.62)))); vec3 mc=f.rgb*mix(vec3(.20,.18,.42),vec3(1.05,1.05,1.12),li); c=mix(c,mc*1.35+halo*pow(ll,6.)*.35,f.a*mk); } }
  /* thin clouds high up, combed by the wind */
  if(v.y>.01&&high>.01){ vec2 q=v.xz/(v.y+.20); q=mat2(vec2(.8,.6),vec2(-.6,.8))*q+vec2(w_time*.0010,0.); float bow=(textureLod(w_noise,q*.035,2.).r-.5)*1.1; q.y+=bow; float n=textureLod(w_noise,vec2(q.x*.030,q.y*.21),1.).r*.62+textureLod(w_noise,vec2(q.x*.075,q.y*.67)+.3,1.).g*.38, big=textureLod(w_noise,q*.045+.6,2.).r; float al=smoothstep(.50,.86,n)*smoothstep(.62-.42*high,.80,big)*smoothstep(.04,.34,v.y)*.50; vec3 cc=mix(cloud,warm,pow(a,3.)*.5*up); c=mix(c,cc,al); }
  if(flash.w>.002) c+=lit_within(v,.55)+vec3(1.0,.98,1.25)*bolt(v)*1.6;
  if(iced.w>.004){ float g=degrees(acos(clamp(dot(v,iced.xyz),-1.,1.))); vec3 hue=mix(vec3(1.15,.62,.40),vec3(.72,.88,1.15),smoothstep(21.2,23.6,g)); c+=hue*smoothstep(20.6,21.6,g)*smoothstep(28.,21.8,g)*iced.w*.34; c+=vec3(.75,.88,1.1)*smoothstep(45.,46.5,g)*smoothstep(51.,46.5,g)*iced.w*.07;
    float side=exp(-pow((v.y-iced.y)*24.,2.)); c+=side*(mix(vec3(1.3,.70,.42),vec3(.95,1.0,1.2),smoothstep(22.,24.,g))*smoothstep(21.,22.4,g)*smoothstep(29.,22.6,g)*1.35+vec3(.7,.82,1.)*.05*smoothstep(80.,20.,g))*iced.w;      /* his two dogs, and the pale line through them */
    float over=dot(h,normalize(iced.xz+vec2(1e-5))); c+=vec3(1.1,.92,.78)*smoothstep(.9988,1.,over)*smoothstep(16.,0.,g)*iced.w*.35; }
  /* under the edge of the world: the air's own colour */
  c=mix(c,air_colour(v),smoothstep(.015,-.02,v.y)); ALBEDO=c; }
