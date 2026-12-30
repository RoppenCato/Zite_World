shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
/* plant.gdshader for thousands at once (src/world/plants.gd): each with a shade of its own, going over into its far picture. */
#define MANY
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
#include "res://shaders/many.gdshaderinc"
#include "res://shaders/plant.gdshaderinc"
