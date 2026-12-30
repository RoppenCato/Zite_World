shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
/* A creature in the Book of Beasts (src/ui/beasts_figure.gd): the same light at every hour and in every land, so that the page by night is the page by day. The light stands with the eye:
   a warm lamp over the left shoulder, a cool sky, a rim from behind on both sides. Colours in COLOR, linear; its alpha is how much it does not shine by itself. Owner: Vera. */
global uniform sampler2D w_noise : repeat_enable, filter_linear_mipmap;
instance uniform vec3 tint : source_color = vec3(1.); instance uniform float flash = 0.; instance uniform float fade = 0.;
varying vec4 vC; varying vec3 vW;
void vertex(){ vC=vec4(COLOR.rgb*tint,COLOR.a); vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
float steps(float l){ float w=l*.5+.5; return smoothstep(.40,.62,w)*.55+smoothstep(.60,.92,w)*.45; }
void fragment(){
  float edge=0.; if(fade>.002){ float k=textureLod(w_noise,vW.xy*.55+vW.z*.31,0.).g*.55+textureLod(w_noise,vW.zy*1.7,0.).b*.25+.2, f=k-fade*1.12; if(f<0.) discard; edge=1.-smoothstep(0.,.09,f); }
  vec3 n=normalize(NORMAL); vec3 c=vC.rgb; float own=1.-vC.a;
  float key=steps(dot(n,normalize(vec3(-.55,.72,.62)))), up=n.y*.5+.5;
  vec3 warm=mix(vec3(1.05,.72,.62),vec3(1.10,1.02,.92),smoothstep(0.,.6,key))*key*.98;
  vec3 sky=mix(vec3(.30,.24,.42),vec3(.44,.52,.70),smoothstep(0.,1.,up));
  vec3 fill=vec3(.95,.90,1.)*.22*clamp(dot(n,normalize(vec3(.7,.1,.8))),0.,1.);
  float f=1.-clamp(dot(n,VIEW),0.,1.), r=smoothstep(.50,.95,f);
  vec3 rim=vec3(1.,.86,.62)*r*clamp(-n.x*.9+.35,0.,1.)*.55+vec3(.42,.92,1.)*r*clamp(n.x*.9+.45,0.,1.)*.75;
  float h=pow(clamp(dot(n,normalize(vec3(-.40,.62,.95))),0.,1.),38.);
  ALBEDO=c*(1.-own)*(warm+sky+fill)+rim*(c*.75+.07)+c*own*1.9+vec3(1.,.95,.85)*h*(c*.45+.04)*.6+vec3(.65,.85,1.)*edge*1.6+vec3(1.,.93,.82)*flash*.5;
}
