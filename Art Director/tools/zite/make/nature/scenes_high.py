"""The judging scenes of dragonspine, goldsands and frostfang; scene.py takes them in."""
import numpy as np, math
from kit import *
from scene import roll
a_ = lambda v: np.asarray(v, float)
MORE = {}
MORE['dragonspine'] = dict(land=lambda x, y: roll(.45)(x, y) + 2.6 * ss(5, 15, a_(y)), ground=('#6a8f7c', '#8f80c4', '#e6eeff', '#c9b2dc'), way=lambda x, y: x - 2.4 * np.sin(y * .22 + .2) + .6, wide=1.0,
    things=[('crystal_giant_a', 8.6, 11.0, 0), ('spire_b', -8.6, 13.0, 12), ('spire_a', 1.0, 16.4, 0, .9), ('cliff_c', 15.0, 14.6, -28), ('cliff_a', -15.4, 11.4, 34), ('cliff_b', -3.0, 17.2, -6), ('pine_a', -5.0, 6.2, 0), ('pine_b', 5.8, 3.8, 170), ('pine_c', 12.2, 5.0, 40), ('snowpine_a', -10.6, 5.6, 0), ('snowpine_b', 4.4, 11.4, 0), ('snowpine_a', -12.6, .6, 120), ('snowpine_b', 14.2, -.4, 60), ('dwarfpine_a', -4.6, -1.6, 0),
        ('crystal_a', 3.2, 1.4, 0), ('crystal_b', -7.0, 2.4, 20), ('crystal_c', 7.4, -2.4, 10), ('crystal_d', 2.6, 7.6, 0), ('crystal_small_a', -2.7, 1.6, 0), ('crystal_small_b', 3.7, -3.4, 30), ('crystal_small_a', 1.6, 4.4, 90), ('boulder_b', -5.6, 9.6, 14), ('boulder_a', 10.6, .6, -10), ('rock_a', -7.6, -2.6, 0), ('rock_b', -3.4, 4.4, 0), ('rock_c', 4.6, -.6, -15), ('rock_d', -2.6, -4.6, 10), ('nest_a', 10.4, -5.4, 0), ('bones_a', -6.6, -5.6, 0), ('log_a', 4.6, -6.4, 15), ('bush_a', -8.4, .2, 0), ('bush_a', 6.4, 1.2, 60), ('fern_a', -5.6, .6, 0)],
    drifts=[(['heather_a'], 34, -5.6, -3.4, 5, 3, 10), (['heather_a'], 30, 6.5, -4.4, 5, 2.6, -10), (['alpine_a'], 14, 1.5, -6.6, 3, 1.6, 0), (['alpine_b'], 14, -1.9, 1.4, 3, 3, 0), (['alpine_a', 'alpine_b'], 16, 4, 2.4, 6, 3, 0), (['heather_a'], 16, -8, 7, 5, 2.4, 0), (['fern_a'], 9, -8, 3.4, 4, 3, 0), (['fern_a'], 7, 8, 2.8, 4, 2, 0)])
