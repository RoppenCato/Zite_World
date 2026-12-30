shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
/* Takes the far picture of a plant (src/world/plants.gd): look 0 its colours, 1 which way it faces to the right and up, and how much it glows. */
uniform float look = 0.;
instance uniform float cut = -1e6; /* what lies under the ground would hang into the next picture */
varying vec3 vN; varying float vY;
void vertex(){ vY=VERTEX.y; vN=normalize(mat3(VIEW_MATRIX)*mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){ if(vY<cut) discard; vec3 n=normalize(vN); if(look<.5) ALBEDO=clamp(COLOR.rgb*(1.+(UV.y-.5)*.24*step(.02,UV.x)),0.,1.); else ALBEDO=vec3(n.xy*.5+.5,1.-COLOR.a); }
