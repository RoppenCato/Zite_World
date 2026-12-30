/* What every shader of the world shares: how light falls on a thing, the air between it and the eye, the wind. Owner: Keith.
   Godot's own lights are used: the sun or the moon (a DirectionalLight3D, with its shadows), every lamp and every spell (OmniLight3D). Only how a surface answers them is ours: soft and wrapped, in two gentle steps, warm where light
   goes over into shade, and shade that has a colour of its own (sky above, bounce below).
   Whoever writes a shader for the world:   #include "res://shaders/light.gdshaderinc"
       fragment():  ALBEDO = c * a; EMISSION = glow; IRRADIANCE = vec4(shade(world_normal, world_place), 1.0); FOG = air(world_place);
       light():     DIFFUSE_LIGHT += lit(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL);
   All values are set once a frame by src/world/sky.gd. */
global uniform float w_time;                                  // seconds
global uniform vec4 w_wind;                                   // which way (x, z), how strong (1 an ordinary day), how far the gusts have come
global uniform vec3 w_eye; global uniform vec3 w_hero;
global uniform vec3 w_sun_dir; global uniform vec4 w_sun;     // to the sun or the moon; its light, and how much it is night
global uniform vec3 w_up; global uniform vec3 w_side; global uniform vec3 w_down;      // the light of the sky from above, from all round, and what the ground throws back
global uniform vec4 w_fog; global uniform vec4 w_fog_sun; global uniform vec3 w_fog_far;      // the air: its colour and how thick; on the sun's side (and how much); across from it
global uniform vec4 w_mist;                                   // low mist: how much, from what height, how deep; and how strong the clouds' shadows are
global uniform float w_clear;                                 // so many metres from the eye the low mist leaves alone (Moods, "clear")
global uniform vec4 w_wet;                                    // wet, snow lying, rain falling, how much it is dusk
global uniform vec4 w_own;                                    // the lands' own weathers: heat, witchlight; and how far the wind has carried what goes with it (x, z)
global uniform sampler2D w_noise : repeat_enable, filter_linear_mipmap;      // r soft clouds, g finer ones, b grain, a cells

/* two numbers by lot for a square of a grid, always the same ones; whole numbers, or it tears far from the middle */
vec2 lots(vec2 i){ uvec2 u=uvec2(ivec2(i))*1664525u+1013904223u; u.x+=u.y*1664525u; u.y+=u.x*1664525u; u^=u>>uvec2(16u); u.x+=u.y*1664525u; u.y+=u.x*1664525u; u^=u>>uvec2(16u); return vec2(u&uvec2(65535u))/65535.; }
/* what thins out goes in dots; those that are nearly gone go, and nearly whole is whole, or a few lone dots hang in the air */
float dither(vec2 frag){ return .14+.64*fract(52.9829189*fract(dot(frag,vec2(.06711056,.00583715)))); }
float grey(vec3 c){ return dot(c,vec3(.27,.62,.11)); }

/* ---- the air: warm on the sun's side, cool and violet across from it, so that distance is beautiful; thicker low down */
vec3 air_colour(vec3 v){ float a=dot(normalize(v.xz+vec2(1e-5)),normalize(w_sun_dir.xz+vec2(1e-5)))*.5+.5; vec3 c=mix(w_fog.rgb,w_fog_far,(1.-a)*(1.-a)*.8); return mix(c,w_fog_sun.rgb,pow(a,4.)*w_fog_sun.a); }
vec4 air_from(vec3 p,vec3 eye){ vec3 r=p-eye; float d=length(r); vec3 v=r/max(d,.001); float f=1.-exp(-pow(d*w_fog.a,1.35)); f*=.93;
  if(w_mist.x>.002){ float H=w_mist.z, a=max(eye.y-w_mist.y,0.), b=max(p.y-w_mist.y,0.), k=b-a, m=abs(k)<.05?exp(-a/H):(exp(-a/H)-exp(-b/H))*H/k; m*=.6+.8*smoothstep(.35,.65,textureLod(w_noise,p.xz*.0071+w_time*vec2(.0017,.0008),0.).r); float low=.92*(1.-exp(-w_mist.x*.03*max(d-w_clear,0.)*m)); f=1.-(1.-f)*(1.-low);
    if(w_own.y>.01){ /* witchlight: the mist shines from within, and the light goes through it in slow waves */ float n=textureLod(w_noise,p.xz*.0043+w_time*vec2(.0050,.0031),0.).r, w=sin(dot(p.xz,vec2(.037,.023))-w_time*.5+n*10.)*.5+.5; vec3 c=air_colour(v); return vec4(c+mix(vec3(.10,.62,.34),vec3(.42,.70,.16),n*n*2.)*w_own.y*(.16+1.25*w*w*w)*low*(.45+.55*w_sun.w),f); } }
  return vec4(air_colour(v),f); }

/* ---- the light that is not the sun's: what faces up takes the sky, what faces down the ground's bounce */
vec3 shade(vec3 n){ float u=n.y; vec3 c=mix(w_side,w_up,smoothstep(-.15,1.,u)); return mix(c,w_down,smoothstep(.25,-.95,u)); }

/* the shadows of the clouds going over the land */
float cloud_shadow(vec2 p){ if(w_mist.w<.01) return 1.; vec2 q=p-w_own.zw*2.2; float a=textureLod(w_noise,q*.0021,0.).r*.7+textureLod(w_noise,q*.0073+.3,0.).r*.3; return 1.-w_mist.w*smoothstep(.50,.62,a); }

/* ---- how a surface answers a light: two soft steps, a warm edge between light and shade */
float steps(float l){ float w=l*.5+.5; return smoothstep(.44,.62,w)*.56+smoothstep(.60,.90,w)*.44; }
vec3 lit(vec3 n,vec3 l,vec3 c,float att,bool sun){ float d=dot(n,l); if(sun){ float k=steps(d); vec3 edge=mix(vec3(1.12,.74,.60),vec3(1.),smoothstep(.0,.55,k)); return c*edge*(k*att)/PI; } return c*(att*smoothstep(-.55,.9,d))/PI; }
/* light that comes through a leaf, a petal, a blade of grass: strongest when one looks towards the sun */
vec3 through(vec3 n,vec3 l,vec3 v,vec3 c,float att,float much){ float b=pow(clamp(dot(-v,l),0.,1.),3.); return c*att*much*(.28*smoothstep(-.9,.4,-dot(n,l))+.95*b)/PI; }
/* a rim of light on whoever moves */
float rim_of(vec3 n,vec3 v){ float f=1.-clamp(dot(n,v),0.,1.); return smoothstep(.58,.92,f); }

/* ---- wind. A gust goes over the land with it: 0 between them, 1 in the middle of one */
float gust(vec2 p){ vec2 d=normalize(w_wind.xy+vec2(1e-5)); float s=dot(p,d)-w_wind.w, t=dot(p,vec2(-d.y,d.x)); float n=textureLod(w_noise,vec2(s*.0062,t*.0024),0.).r*.65+textureLod(w_noise,vec2(s*.021,t*.009)+.37,0.).g*.35; return smoothstep(.36,.72,n); }
