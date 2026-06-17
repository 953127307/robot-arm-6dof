"""Trim the white margins around FreeCAD's saved render and re-pad evenly,
so the arm is centred and filling the frame regardless of how ViewFit framed it."""
from PIL import Image, ImageChops

src = r"D:\Upwork-demos\robot-arm-6dof\arm_freecad_iso.png"
im = Image.open(src).convert("RGB")

# autocrop to non-white content
bg = Image.new("RGB", im.size, (255, 255, 255))
bbox = ImageChops.difference(im, bg).getbbox()
im = im.crop(bbox)
w, h = im.size

# uniform 7% margin
pad = int(max(w, h) * 0.07)
canvas = Image.new("RGB", (w + 2 * pad, h + 2 * pad), (255, 255, 255))
canvas.paste(im, (pad, pad))
canvas.save(src)
print("trimmed -> %s  final %dx%d" % (src, *canvas.size))

# small preview for inspection (<2000px)
prev = canvas.copy()
prev.thumbnail((1500, 1500))
prev.save(r"D:\Upwork-demos\robot-arm-6dof\_preview_freecad.png")
print("preview saved")
