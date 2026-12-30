shader_type spatial;
render_mode unshaded, blend_mix, fog_disabled, depth_draw_never, cull_front, shadows_disabled;
/* An edge of light round a figure (material_overlay): its own shape a little larger, set back behind the figure so that it is seen only round it; as thick from afar as from near. For whom the pointer is on (src/fx/fx_ring.gd). Owner: Stan. */
uniform vec4 colour : source_color = vec4(1.,.8,.3,1.);
uniform float thick = 2.4;      // in pixels of a picture 900 high
uniform float back = .45;       // metres behind
void vertex(){
	float far=-(MODELVIEW_MATRIX*vec4(VERTEX,1.)).z, size=max(length(MODEL_MATRIX[0].xyz),.001);
	VERTEX+=normalize(NORMAL)*clamp(far*.0011*thick,.012,.16)/size;
	vec4 v=MODELVIEW_MATRIX*vec4(VERTEX,1.), b=PROJECTION_MATRIX*vec4(v.xyz*(1.+back/max(length(v.xyz),.1)),1.); POSITION=PROJECTION_MATRIX*v; POSITION.z=b.z/b.w*POSITION.w;
}
void fragment(){ ALBEDO=colour.rgb*1.25; ALPHA=colour.a; }
