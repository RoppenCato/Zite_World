"""The one noise every shader of the world asks: r soft clouds, g finer ones, b grain, a cells (0 in their middle, 1 at their edge). Repeats without a seam.      python tools/worldart/noise.py"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from brush import *
n = 512
f1, f2, *_ = cells(n, 144, 5, 1.)
a = np.stack([noise(n, 1, 2.2, 2), noise(n, 2, 1.9, 6), noise(n, 3, .6, 20), np.clip(1 - (f2 - f1) / .8, 0, 1)], -1)
Image.fromarray((a * 255 + .5).astype(np.uint8)).save(os.path.join(os.path.dirname(__file__), '..', '..', 'game', 'world', 'tex', 'mottle.png'))
