shader_type spatial;
render_mode unshaded, blend_premul_alpha, fog_disabled, depth_draw_never, cull_back, shadows_disabled;
/* Ice and crystal: seen through, bright at its rim and its edges. */
#define GLASS
#include "res://shaders/fx/ice.gdshaderinc"
