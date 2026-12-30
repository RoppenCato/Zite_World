shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
/* Trees, bushes, flowers. Colours in the corners as in thing.gdshader. UV.x how much the wind takes a corner (0 the trunk and all stone, 1 a leaf's tip), UV.y a number of its own for each clump of leaves (0 to 1): its phase and its shade.
   Normals point outward from the whole crown, so that a tree takes the light as one form: they are used as they come, never flipped on a back face (Percy, AD).
   For many at once (MultiMesh with custom data): INSTANCE_CUSTOM  r: tint, a number of its own; g: 1 less; see src/world/plants.gd. Look.mat("plant"). */
#include "res://shaders/light.gdshaderinc"
#include "res://shaders/weather.gdshaderinc"
#include "res://shaders/plant.gdshaderinc"
