# PyInstaller spec file for Neuro Blender: it makes the program for users with no Python.
# docs/public/executable.md tells how to use it. Build on each system: PyInstaller does not build for another system.
#   cd <path of the neuro-blender folder>/packaging
#   conda activate neuro-blender
#   pyinstaller --noconfirm neuro_blender.spec
# The result goes into packaging/dist/: NeuroBlender/ (Windows) or Neuro Blender.app (Mac).
# The version comes from the environment variable NEURO_BLENDER_VERSION (the GitHub workflow sets it from the tag).
import os
import sys

from PIL import Image, ImageDraw

REPO = os.path.dirname(SPECPATH)                        # SPECPATH: the folder of this file (PyInstaller sets it)
sys.path.insert(0, REPO)
from frontends.theme import RED, WHITE                  # the colours of the icon of the window

VERSION = os.environ.get("NEURO_BLENDER_VERSION", "0.0.0")

# The icon: the same drawing as the icon of the window (frontends/window.py), 8 times larger.
# PyInstaller makes the .ico file (Windows) or the .icns file (Mac) from this PNG file.
os.makedirs(workpath, exist_ok=True)                    # workpath: packaging/build/neuro_blender (PyInstaller sets it)
ICON = os.path.join(workpath, "icon.png")
icon = Image.new("RGBA", (256, 256), RED)
draw = ImageDraw.Draw(icon)
draw.rectangle((72, 72, 183, 183), fill=WHITE)
draw.rectangle((104, 104, 151, 151), fill=RED)
icon.save(ICON)

a = Analysis(
    [os.path.join(REPO, "main.py")],
    pathex=[REPO],
    binaries=[],
    # Blender runs these two files with its own Python: they stay plain .py files, next to the back end.
    datas=[
        (os.path.join(REPO, "backend", "blender_render.py"), "backend"),
        (os.path.join(REPO, "backend", "blender_protocol.py"), "backend"),
    ],
    hiddenimports=[],          # the hook of tkinterdnd2 (the drop library) collects its tkdnd files
    hookspath=[],
    hooksconfig={"matplotlib": {"backends": "Agg"}},   # the tool writes image files only (matplotlib.use("Agg"))
    runtime_hooks=[],
    excludes=["PySide6", "PySide2", "PyQt6", "PyQt5"],     # Qt: the tool uses no Qt window, but a package can bring it
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name="NeuroBlender",
    icon=ICON,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,                 # UPX makes antivirus programs block the program more often
    console=False,             # the window only: no terminal window
    disable_windowed_traceback=False,   # an error at the start shows a window with the error
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="NeuroBlender",
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="Neuro Blender.app",
        icon=ICON,
        bundle_identifier="ch.epfl.neuroblender",
        version=VERSION,
        info_plist={
            "NSHighResolutionCapable": True,
            "CFBundleShortVersionString": VERSION,
        },
    )
