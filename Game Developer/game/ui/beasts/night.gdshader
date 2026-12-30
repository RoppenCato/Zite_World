shader_type canvas_item;
/* The picture of a creature in the Book of Beasts: a shape cut out of the night until he has felled one, then it fills with its colours from the feet up. Owner: Vera.
   fill 0 the night, 1 its colours;  pre 1: a living one, out of a viewport (its colours are multiplied by their alpha, in linear light);  light: the colour of the edge, the land's;  much: how wide the picture is, in units. */
uniform float fill = 0.; uniform float pre = 0.; uniform vec4 light : source_color = vec4(.6,.75,1.,1.); uniform vec2 much = vec2(200.); uniform float seed = 0.; uniform float dim = 0.;
varying vec4 with;
void vertex(){ with=COLOR; }
vec3 lin(vec3 c){ return mix(pow((c+.055)/1.055,vec3(2.4)),c/12.92,step(c,vec3(.04045))); }
vec3 enc(vec3 c){ return mix(1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,c*12.92,step(c,vec3(.0031308))); }
float lot(vec2 p){ p=fract(p*vec2(.1031,.1030)+seed*.0137); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*31.7+p.y*17.3); }
float soft(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(lot(i),lot(i+vec2(1,0)),f.x),mix(lot(i+vec2(0,1)),lot(i+vec2(1,1)),f.x),f.y); }
/* stars on a grid: one in some of the squares, each breathing slowly in its own time */
float stars(vec2 p,float n){ vec2 i=floor(p/n), f=p/n-i; float a=lot(i+3.7); if(a<.62) return 0.; vec2 at=vec2(.25)+.5*vec2(lot(i+11.),lot(i+23.)); float d=length(f-at)*n, s=.55+1.1*lot(i+41.);
  float b=.55+.45*sin(TIME*(.35+.5*a)+a*40.); return b*(exp(-d*d/(s*s*.8))+.16*exp(-d*d/(s*s*14.))); }
void fragment(){
  vec4 t=texture(TEXTURE,UV); if(pre>.5&&t.a>.003) t.rgb=enc(clamp(lin(t.rgb)/t.a,0.,1.));
  vec2 p=UV*much; float al=t.a;
  /* the edge: how much of what is round this point is not the creature */
  float out_=0., lit=0.; for(int k=0;k<8;k++){ float a=float(k)*.7854; vec2 d=vec2(cos(a),sin(a)); float o=1.-texture(TEXTURE,UV+d*2.6/much).a; out_+=o; lit+=o*clamp(-d.y*.7-d.x*.45+.35,0.,1.); }
  float rim=clamp(lit*.34,0.,1.);
  vec3 night=mix(vec3(.075,.080,.235),vec3(.026,.030,.125),clamp(UV.y*1.2,0.,1.)); float cloud=soft(p*.018+vec2(0.,TIME*.03))*.65+soft(p*.047+7.)*.35; night+=vec3(.10,.06,.24)*smoothstep(.45,.95,cloud)+light.rgb*.05*smoothstep(.35,.8,1.-cloud);
  float grid=clamp(max(much.x,much.y)*.105,20.,52.);      /* a few stars, however large the shape is */
  float inside=1.-clamp(out_*.25,0.,1.); night+=(vec3(.92,.95,1.)*(stars(p,grid)+.6*stars(p+400.,grid*.58)))*inside*.85; night+=light.rgb*rim*.62+mix(light.rgb,vec3(1.),.45)*pow(rim,1.6)*.55;
  /* the colours rise from the feet, with a soft bright front */
  float up=1.-UV.y+(soft(p*.030+vec2(TIME*.6,0.))-.5)*.16, front=fill*1.42-.21; float k=smoothstep(front+.045,front-.045,up); float glow=exp(-pow((up-front)/.055,2.))+.35*exp(-pow((up-front)/.17,2.));
  vec3 c=mix(night,t.rgb,k); c+=vec3(1.,.86,.52)*glow*step(.001,fill)*step(fill,.999); c=mix(c,vec3(.05,.06,.17),dim);
  COLOR=vec4(c,al)*with; }
