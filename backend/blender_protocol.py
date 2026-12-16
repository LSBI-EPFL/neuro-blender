"""
The agreement between the tool and its Blender script (blender_render.py). Both sides import this file, so that
the two sides cannot disagree.

  - The scene file (5_scene.json) has the value "format": SCENE_FORMAT and the keys in SCENE_KEYS.
  - Blender writes its progress as one line for each event: PREFIX + JSON. Example:
        NEURO_BLENDER {"event": "built", "name": "Top PI - PI"}
    Events: "built" (one 3D object), "device" (graphics card or processor), "rendering", "saved view" (one test
    image), "saved" (the .blend file or the final image), "warning" (a problem that does not stop the render).
"""
import json
import math

PREFIX = "NEURO_BLENDER "
SCENE_FORMAT = 1
SCENE_KEYS = ("format", "objects", "coatings", "top_object", "guides", "labels", "width", "quality")
MINIMUM_BLENDER = (5, 0)          # the tool is tested with Blender 5.0


def message(event, **values):
    """One progress line (Blender side)."""
    return PREFIX + json.dumps(dict(event=event, **values))


class BendPath:
    """How one cleaved layer bends (the "bend" of an object in the scene file). It is flat up to the hinge line
    (y = hinge_y), then it turns smoothly over the bend length up to its full angle, and then it continues straight.
    The face at z = hinge_z keeps its length; the rest of the layer keeps its thickness.
    Blender (blender_render.py) bends the 3D objects with it, and the window bends its 3D preview with it."""

    def __init__(self, b):
        import numpy as np
        self.np = np
        self.y0, self.z0, self.length = b["hinge_y"], b["hinge_z"], b["length"]
        self.full = math.radians(b["angle"])
        self.s = np.linspace(0.0, self.length, 400)
        t = self.s / self.length
        self.phi = self.full * t * t * (3 - 2 * t)                     # smooth start and smooth end
        step = self.s[1] - self.s[0]
        self.cy = np.concatenate([[0.0], np.cumsum((np.cos(self.phi[1:]) + np.cos(self.phi[:-1])) / 2 * step)])
        self.cz = np.concatenate([[0.0], np.cumsum((np.sin(self.phi[1:]) + np.sin(self.phi[:-1])) / 2 * step)])

    def frame(self, y):
        """Return (y, z, angle) of the hinge face at the flat position y."""
        s = y - self.y0
        if s <= 0:
            return y, self.z0, 0.0
        if s <= self.length:
            return (self.y0 + float(self.np.interp(s, self.s, self.cy)),
                    self.z0 + float(self.np.interp(s, self.s, self.cz)), float(self.np.interp(s, self.s, self.phi)))
        extra = s - self.length                                         # after the bend: straight
        return (self.y0 + self.cy[-1] + extra * math.cos(self.full),
                self.z0 + self.cz[-1] + extra * math.sin(self.full), self.full)

    def point(self, x, y, z):
        """Move one point of the flat layer to its place in the bent layer. Return (x, y, z)."""
        fy, fz, a = self.frame(y)
        h = z - self.z0
        return x, fy - h * math.sin(a), fz + h * math.cos(a)


def read(line):
    """A progress line -> its event as a dictionary. Any other line of Blender output -> None."""
    if not line.startswith(PREFIX):
        return None
    try:
        return json.loads(line[len(PREFIX):])
    except ValueError:
        return None
