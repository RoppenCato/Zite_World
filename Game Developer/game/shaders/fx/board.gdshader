shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
/* The moment over a piece on a board when a scroll is laid on it (src/fx/fx_board.gd). p: 0 in the middle of the piece, 1 at its edge; the card reaches to 2.4, so that light may leave it.
   kind 2: a line of light reads the piece from top to bottom and writes on it, and small lights are drawn in; 0: it took: it answers with gold; 1: it did not: the writing goes out, cracks run over the piece, ash falls. strong: 0 sure, 1 bold, 2 mad */
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float u = 0.;            // 0..1 of its life
uniform float kind = 0.;
uniform float strong = 0.;
uniform float own = 0.;
uniform vec3 c0 : source_color = vec3(1.,.97,.84);
uniform vec3 c1 : source_color = vec3(1.,.76,.24);
uniform vec3 c2 : source_color = vec3(.62,.24,.03);
float h1(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
float box(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
/* a star of four points; the longer the arms, the brighter */
float star(vec2 q,float s){ q=abs(q)/max(s,.001); float d=exp(-dot(q,q)*9.)*.9+exp(-q.x*26.)*exp(-q.y*2.6)*.9+exp(-q.y*26.)*exp(-q.x*2.6)*.9; return d*smoothstep(1.4,.5,max(q.x,q.y)); }
void fragment(){
	vec2 p=(UV*2.-1.)*2.4; float sd=box(p,vec2(1.),.18), in_=smoothstep(.02,-.02,sd), r=length(p), a=atan(p.y,p.x)/6.2831853; vec3 c=vec3(0.); float al=0.;
	if(kind>1.5||kind<.5){
		bool reading=kind>1.5; float reads=reading?smoothstep(0.,.92,u)*.6+u*.4:1., y=mix(-1.15,1.15,reads), gone=reading?1.:1.-smoothstep(0.,.10,u), t=reading?0.:clamp(u+.02,0.,1.), e=1.-pow(1.-t,3.), out_=1.-smoothstep(.45,1.,t);
		float line=exp(-abs(p.y-y)*16.)*in_*gone, wake=smoothstep(y+.02,y-.02,p.y)*exp((p.y-y)*(reading?.9:.4))*in_*gone, f=texture(noise,p*.35+vec2(own,u*.6)).b;
		float marks=smoothstep(.42,.62,texture(noise,vec2(p.x*.55+own,floor(p.y*4.5)*.37)).g)*step(.30,fract(p.y*4.5))*step(fract(p.y*4.5),.78)*wake;      // what was written stands on the piece for a moment
		float frame=exp(-abs(sd)*mix(16.,9.,t))*step(.001,t)*out_, bloom=exp(-max(sd,0.)*mix(5.,2.2,e))*step(.001,t)*out_*(1.-in_*.55);
		float n=9.+strong*4., ray=pow(max(texture(noise,vec2(a*n*.13+own,.37)).b,0.),1.5)*1.3+pow(texture(noise,vec2(a*n*.31+own*2.,.71)).r,3.)*.8, l=mix(1.05,2.3+.1*strong,clamp(ray,0.,1.))*mix(.6,1.,e); float rays=smoothstep(l,l*.35,r)*smoothstep(.7,1.05,max(abs(p.x),abs(p.y)))*step(.001,t)*pow(1.-t,1.4);
		float ring=exp(-abs(sd-e*1.15)*13.)*step(.001,t)*(1.-t)*.8, s=0.;
		for(int i=0;i<14;i++){ float k=float(i)+own*31., w=6.2831853*(float(i)/14.+.04*h1(k)), d0=.75+.35*h1(k+9.), v=.55+.85*h1(k+3.); vec2 at=vec2(cos(w),sin(w))*(d0+v*e)-vec2(0.,.45*t*t); s+=star(p-at,(.20+.16*h1(k+5.)+.05*strong)*(1.-t)*step(.001,t)*(.6+.4*sin(u*40.+k*7.))); }
		float heart=exp(-r*r*2.2)*step(.001,t)*pow(1.-t,2.);
		if(reading){ for(int i=0;i<10;i++){ float k=float(i)+own*23., b=h1(k)*.55, q=clamp((u-b)/.42,0.,1.), w=6.2831853*h1(k+4.)+q*1.6; vec2 at=vec2(cos(w),sin(w))*mix(2.1,.15,q*q); s+=star(p-at,.17*smoothstep(0.,.25,q)*step(q,.995)); } ring=exp(-abs(sd)*14.)*.55*smoothstep(.2,1.,u); }
		float d=clamp(line+wake*.38*(.5+f)+marks*.8+frame*.95+bloom*.55*(.6+.8*f)+rays*.75+ring+s+heart*.6,0.,1.), v=clamp(line*1.1+marks*.7+frame*.62+bloom*.30+rays*.55+ring*.55+s*.95+heart*.9,0.,1.);
		c=mix(c2,c1,smoothstep(.02,.45,v)); c=mix(c,c0,smoothstep(.55,1.,v)); al=d; c*=d; al*=.72;
	} else {
		float t=u, out_=1.-smoothstep(.55,1.,t), line=smoothstep(.42,.62,texture(noise,vec2(p.x*.55+own,floor(p.y*4.5)*.37)).g)*step(.30,fract(p.y*4.5))*step(fract(p.y*4.5),.78)*in_*(1.-smoothstep(0.,.16,u-.10*h1(floor(p.y*4.5))));      // what was written goes out, line by line
		float n1=texture(noise,p*.21+own).r, n2=texture(noise,p*.47-own).r, crack=smoothstep(.030,.004,abs(n1-.5+.25*(n2-.5)))*smoothstep(.0,.28,t*1.7-r*.75)*in_;
		float veil=in_*smoothstep(0.,.18,t)*out_*(.55+.25*n2), rim=exp(-abs(sd)*15.)*smoothstep(0.,.1,t)*out_*.6;
		c=mix(vec3(.05,.035,.09),vec3(.10,.07,.16),n2)*veil; al=veil;
		vec3 vio=vec3(.52,.40,.72); float k=crack*out_; c=mix(c,vio*mix(1.1,.35,t),k); al=max(al,k); c+=vio*.55*rim; al=max(al,rim*.7); c=mix(c,mix(c1,vio,smoothstep(0.,.10,u))*.75,line*.75); al=max(al,line*.75);
		for(int i=0;i<16;i++){ float q=float(i)+own*17., b=.10*h1(q+2.), s=clamp((t-b)/(1.-b),0.,1.); vec2 at=vec2((h1(q)*2.-1.)*.95+.16*sin(s*7.+q*3.),(h1(q+5.)*2.-1.)*.8+1.35*s*s+.1*s); vec2 z=p-at; float w=q*2.+s*4.; z=mat2(vec2(cos(w),sin(w)),vec2(-sin(w),cos(w)))*z; float g=smoothstep(.02,-.02,box(z,vec2(.065,.04)*(1.-.5*s),.01))*step(.001,s)*(1.-smoothstep(.6,1.,s)); vec3 ash=mix(vec3(.62,.58,.66),vec3(.95,.52,.22),step(.8,h1(q+8.))*(1.-s)); c=mix(c,ash,g*.9); al=max(al,g*.9); }
	}
	float edge=smoothstep(2.4,2.0,max(abs(p.x),abs(p.y))); COLOR=vec4(c*edge,al*edge);
}
