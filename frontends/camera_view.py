"""
The 3D view of the window: the user turns the device with the mouse to select the angles of a view (step 4,
"My own angles").

matplotlib draws the device (the top face of each layer, bent as in Blender) with the same camera angles as Blender:
turn = degrees around the device (0 = from the side, the tip on the right; 90 = from the tip), height = degrees
above the device (0 = eye level; 90 = from directly above). matplotlib draws into an image (Agg), and the image pane
of the window shows the image. So the program needs no other matplotlib part.
"""
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

LENS, SENSOR = 70, 36            # the camera of Blender (backend/blender_render.py): lens and sensor width, in mm
DRAG = 0.45                      # degrees of turn for one pixel of mouse movement


def clamp(turn, height):
    """Keep the angles in their ranges: turn -180 to 180 (it goes around), height 0 to 90."""
    turn = (turn + 180) % 360 - 180
    return round(turn), round(min(90, max(0, height)))


class DeviceView:
    """The 3D drawing of the device. faces = [dict(points=[(x, y, z)], colour, alpha)] (backend.step4_build_scene
    .camera_preview). image(width, height, turn, height) gives the drawing as a PIL image."""

    def __init__(self, faces):
        self.faces = faces
        self.size = None
        self.figure = self.axes = self.canvas = None

    def make_figure(self, width, height):
        self.figure = Figure(figsize=(width / 100, height / 100), dpi=100, facecolor="white")
        self.canvas = FigureCanvasAgg(self.figure)
        ax = self.axes = self.figure.add_axes((0, 0, 1, 1), projection="3d")
        ax.add_collection3d(Poly3DCollection(
            [f["points"] for f in self.faces],
            facecolors=[(*to_rgb(f["colour"]), max(0.25, f["alpha"])) for f in self.faces],
            edgecolors=(0.2, 0.2, 0.2, 0.35), linewidths=0.4))
        points = [p for f in self.faces for p in f["points"]]
        low = [min(p[i] for p in points) for i in range(3)]
        high = [max(p[i] for p in points) for i in range(3)]
        for i, set_limits in enumerate((ax.set_xlim, ax.set_ylim, ax.set_zlim)):
            set_limits(low[i], high[i])
        # Real proportions (the z sizes are the drawn thicknesses of the scene, as in Blender).
        ax.set_box_aspect([max(high[i] - low[i], 1e-6) for i in range(3)], zoom=1.0)
        ax.set_proj_type("persp", focal_length=LENS / (SENSOR / 2))
        ax.set_axis_off()
        self.size = (width, height)

    def image(self, width, height, turn, elevation):
        """The drawing from the angles (turn, elevation), as a PIL image of width x height pixels."""
        from PIL import Image
        if self.size != (width, height):
            self.make_figure(width, height)
        self.axes.view_init(elev=elevation, azim=turn)
        self.canvas.draw()
        return Image.frombuffer("RGBA", self.canvas.get_width_height(), self.canvas.buffer_rgba(), "raw", "RGBA", 0, 1)
