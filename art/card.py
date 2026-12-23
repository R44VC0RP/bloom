
import random, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
root = sys.argv[1]; pick = int(sys.argv[2])
wad = open(root + "/doom1.wad", "rb").read()
n, d = struct.unpack("<ii", wad[4:12])
pal = next(wad[o:o+768] for o, s, nm in (struct.unpack("<ii8s", wad[d+i*16:d+i*16+16]) for i in range(n)) if nm.startswith(b"PLAYPAL"))
pal = np.frombuffer(pal, np.uint8).reshape(256, 3)
reds = pal[176:192]            # bright to dark
W, H = 320, 80
random.seed(11)
# Letters, drawn big then reduced so edges stay crisp.
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", 400)
im = Image.new("L", (2400, 560)); dr = ImageDraw.Draw(im); x = 40
for ch in "BLOOM":
    dr.text((x, 20), ch, 255, font=f); x += dr.textlength(ch, font=f) + 14
im = im.crop(im.getbbox()).resize((210, 46), Image.LANCZOS)
m = np.zeros((H, W)); m[8:54, 55:265] = np.asarray(im) / 255
# Drips hang from the bottom of the strokes, with a round heavier tip.
yy, xx = np.mgrid[0:H, 0:W]
solid = m > .5
xs = [60, 68, 79, 99, 109, 120, 141, 148, 160, 184, 193, 203, 224, 231, 246, 257]
ln = [10, 19, 6, 14, 5, 9, 21, 8, 12, 7, 17, 5, 13, 6, 20, 9]
for cx, L in zip(xs, ln):
    col = np.where(solid[:54, min(cx, W-1)])[0]
    if not len(col): continue
    y0 = col.max(); r = 1.6 if L > 11 else 1.1
    for y in range(y0 - 3, y0 + L):
        t = max(0, (y - y0) / L); w = (r + 2.6 * (1 - t) ** 5)
        m[y][np.abs(xx[y] - cx) <= w - .4] = 1
    m[((xx - cx) / (r + .9)) ** 2 + ((yy - (y0 + L)) / (r + 1.7)) ** 2 <= 1] = 1
    if L > 16: m[((xx - cx) / 1.3) ** 2 + ((yy - (y0 + L + 7)) / 1.8) ** 2 <= 1] = 1
solid = m > .5
# Light the shape like a wet bead: height from edge distance, lit from the top left.
h = gf(np.minimum(edt(solid), 5) ** .7, .8)
gy, gx = np.gradient(h); nrm = np.sqrt(gx**2 + gy**2 + .35)
lit = (gx * .55 + gy * .75 + .45) / nrm
rng = np.random.default_rng(3)
shade = np.clip(8.2 - lit * 5.6 + (yy - 8) / 46 * 2.2 + rng.normal(0, .35, (H, W)), 1, 14).astype(int)
strip = np.zeros((H, W, 3), np.uint8)
out = (edt(~solid) <= 1.5) & ~solid
strip[out] = (38, 0, 0)
strip[solid] = reds[shade[solid]]
spec = solid & (lit > 1.02); strip[spec] = (255, 190, 180)
logo = np.dstack([strip, np.where(solid | out, 255, 0).astype(np.uint8)])
b = Image.fromarray(logo); b = b.crop(b.getbbox()); b.quantize(24, method=Image.Quantize.FASTOCTREE).save(root + "/bloom.png", optimize=True); print(b.size)
raw = open(root + "/.toolchain/shots.bin", "rb").read()
fr = Image.frombytes("RGBA", (320, 200), raw[pick*256000:(pick+1)*256000]).convert("RGB")
card = Image.new("RGB", (960, 960))
card.paste(fr.resize((960, 600), Image.NEAREST).resize((960, 720), Image.BOX if False else Image.NEAREST), (0, 0))
card.paste(Image.fromarray(strip).resize((960, 240), Image.NEAREST), (0, 720))
card.save(root + "/card.png", optimize=True)
card.resize((130, 130), Image.LANCZOS).resize((390, 390), Image.NEAREST).save(root + "/.toolchain/thumb.png")
