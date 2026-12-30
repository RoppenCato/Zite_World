/* Lightning far out, for the sky and its clouds alike (heaven.gdshader, cloud.gdshader). flash: the way to it, how bright it is now (Weather). Needs light.gdshaderinc before it. */
uniform vec4 flash;
/* a crooked thread from the clouds to the ground, thin, with a fork; the same one for as long as it stands */
float bolt(vec3 v){ vec2 f=normalize(flash.xz+vec2(1e-5)), h=normalize(v.xz+vec2(1e-5)); float ahead=dot(f,h); if(ahead<.96||flash.w<.12||v.y<-.01||v.y>.24) return 0.; float x=f.x*h.y-f.y*h.x, own=fract(flash.x*.0137+flash.z*.0071), y=v.y;
  float way=(textureLod(w_noise,vec2(y*1.1+own,own*7.),0.).r-.5)*.16*(1.-y*3.)+(textureLod(w_noise,vec2(y*7.+own*3.,.3),0.).g-.5)*.030; float a=abs(x-way), t=smoothstep(.0022,.0004,a)+exp(-a*150.)*.22;
  float y0=.05+.09*own; if(y<y0){ float way2=way+(y0-y)*(own>.5?.9:-.9)+(textureLod(w_noise,vec2(y*9.+own*5.,.7),0.).g-.5)*.02; a=abs(x-way2); t+=(smoothstep(.0016,.0003,a)*.7+exp(-a*200.)*.10)*smoothstep(0.,.03,y); }
  return t*smoothstep(.24,.14,y)*smoothstep(.12,.5,flash.w); }
/* what a cloud takes of it: lit from within, stronger in its thick parts, in veins */
vec3 lit_within(vec3 v,float thick){ if(flash.w<.002) return vec3(0.); float near=max(dot(v,normalize(flash.xyz)),0.), veins=textureLod(w_noise,vec2(atan(v.z,v.x)*1.7,v.y*2.3),0.).r; return mix(vec3(.46,.42,1.),vec3(.86,.92,1.),pow(near,40.))*flash.w*(pow(near,26.)*1.5+pow(near,5.)*.22)*(.25+1.5*smoothstep(.32,.70,veins))*thick; }
