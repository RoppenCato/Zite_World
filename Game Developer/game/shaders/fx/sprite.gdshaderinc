/* The small shapes (world/fx/sprites.png, four by four) as swarm.gdshader and mote.gdshader draw them. */
uniform sampler2D sprites : repeat_disable, filter_linear_mipmap;
varying vec2 vU; varying flat float vS; varying flat float vK; varying flat float vA; varying flat float vN;     // corner; which; how old 0..1; how thick; its own number
void paint(vec2 suv,vec3 vert,mat4 inv,out vec3 col,out float al){
	vec2 cell=vec2(mod(vS,4.),floor(vS/4.)), at=clamp(vU,.01,.99); if(vS>12.5&&vS<13.5){ float k=floor(fract(vN*7.77)*4.); at=(vec2(mod(k,2.),floor(k*.5))+clamp(vU,.03,.97))*.5; }      // four signs in one
	vec2 q=textureLod(sprites,(cell+at)/4.,textureQueryLod(sprites,vU/4.).x).rg;
	/* what burns and what drifts is eaten away as it ages; what is hard only thins */
	float eats=(vS>1.5&&vS<5.5)?1.:0.; float n=textureLod(noise,vU*.32+vN*7.3+vec2(0.,-vK*.25),0.).g;
	float d=q.g*mix(1.,smoothstep(vK*1.15-.22,vK*1.15+.10,n*.62+q.g*.5),eats);
	float v=q.r*mix(1.05,.50,vK*(1.-eats*.35));
	d*=vA*soft(suv,vert.z,inv,vS>3.5&&vS<5.5?.9:.18)*(vS>3.5&&vS<5.5?smoothstep(1.5,7.,-vert.z):near(vert.z));      // smoke thins out a good way before the eye: it never fills the picture
	col=ramp(v)*d*c2.a; al=d*c2.a*(1.-lit());
}
