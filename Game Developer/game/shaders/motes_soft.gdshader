shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled, world_vertex_coords, skip_vertex_transform;
/* Low mist in drifts: as motes.gdshader, but soft where it touches the ground. */
#define SOFT
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/land.gdshaderinc"
#include "res://shaders/motes.gdshaderinc"
