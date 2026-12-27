"""Neutral renders. sheet: fast 2x2 preview. final: separate high-resolution views, original and clay."""
import subprocess, sys, pathlib, tempfile
from common import HERE, path
def blender(*a):
    p = subprocess.run([path("blender"), "-b", "--factory-startup", "--python-exit-code", "3", "-P", str(HERE / "blender_render.py"), "--", *map(str, a)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    if p.returncode: print(p.stdout[-1500:], p.stderr[-1500:]); sys.exit(p.returncode)
def sheet(glb, png, size=480):
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as td:
        blender("preview", glb, td, size)
        im = Image.new("RGB", (2 * size, 2 * size)); d = ImageDraw.Draw(im)
        for i, v in enumerate(("front", "right", "top", "threequarter")):
            xy = (size * (i % 2), size * (i // 2)); im.paste(Image.open(pathlib.Path(td) / f"{v}.png").convert("RGB"), xy)
            d.text((xy[0] + 8, xy[1] + 6), v, fill=(20, 20, 20))
        im.save(png)
if __name__ == "__main__":
    if sys.argv[1] == "sheet": sheet(sys.argv[2], sys.argv[3])
    else: blender("final", *sys.argv[2:])
