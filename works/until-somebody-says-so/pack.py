#!/usr/bin/env python3
"""Packs the rendered layers (room.py) for the page: linear light divided by the layer's own peak, cube root, 8 bit with a grain of one step, JPEG. Usage: pack.py <folder of full layers> <folder of the door's in-between layers>
Writes room/*.jpg and room/layers.json (the peaks the page multiplies back in)."""
import sys, os, glob, json
import numpy as np, OpenEXR
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(HERE, "room"), exist_ok=True); rng = np.random.default_rng(30); peaks = {}
for p in sorted(glob.glob(sys.argv[1] + "/*.exr") + glob.glob(sys.argv[2] + "/*.exr")):
    n = os.path.basename(p)[:-4]; c = OpenEXR.File(p).channels(); a = (c["RGB"] if "RGB" in c else c["RGBA"]).pixels[..., :3]
    closed = n in ("sky0", "lamp0", "phone") or n[:3] == "sun" and n != "sunopen"
    e = float(np.percentile(a, 99.6 if n == "phone" else 98.6)) if closed else float(np.percentile(a, 99.9) * 1.05); peaks[n] = round(e, 5)
    x = np.clip(a / e, 0, 1) ** (1 / 3) * 255 + rng.random(a.shape) - .5
    Image.fromarray(np.clip(x + .5, 0, 255).astype("uint8")).save(os.path.join(HERE, "room", n + ".jpg"), quality=86 if a.shape[1] > 1000 else 80, subsampling=0); print(n, a.shape[1], peaks[n], os.path.getsize(os.path.join(HERE, "room", n + ".jpg")) // 1024, "KB", flush=True)
json.dump(peaks, open(os.path.join(HERE, "room", "layers.json"), "w"), indent=1)
