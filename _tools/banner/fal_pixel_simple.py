"""Declutter the wide pixel cover: keep the key elements, remove extra props."""
import base64, json, os, sys, urllib.request, urllib.error
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(TOOLS))
from fal_key import KEY
SRC = TOOLS + "/out/pixel4/wide_1.png"; OUT = TOOLS + "/out/pixel5"; os.makedirs(OUT, exist_ok=True)
uri = "data:image/png;base64," + base64.b64encode(open(SRC, "rb").read()).decode()
P = ("Make this pixel-art banner much simpler and calmer, with far fewer details. Keep exactly as they are: the girl with "
     "cat-ear headphones at her desk (monitor, rainbow keyboard, mug, PC tower), the pink-orange flame behind her, ONE window "
     "with the sunset city on the left, the pixel text 'Good Games' / 'Better Vibes' with its underline, and one cat beanbag "
     "on the right. REMOVE: all bookshelves and books, the bookcases at both edges, string lights, picture frames, hanging "
     "plants, extra neon gamepads, the second window, most plants. Replace removed areas with plain dark purple wall with a "
     "soft magenta neon glow and a few tiny stars. Keep the same composition band, sizes, positions, framing and 16-bit "
     "pixel-art style with crisp square pixels and the same palette. Lots of calm empty space.")
def run(i):
    body = {"prompt": P, "image_urls": [uri], "num_images": 1, "aspect_ratio": "21:9", "output_format": "png", "resolution": "2K"}
    req = urllib.request.Request("https://fal.run/fal-ai/nano-banana-pro/edit", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Key " + KEY, "Content-Type": "application/json"})
    try: res = json.load(urllib.request.urlopen(req, timeout=400))
    except urllib.error.HTTPError as e: return i, "HTTP %s %s" % (e.code, e.read()[:200].decode(errors="replace"))
    p = f"{OUT}/simple_{i}.png"; urllib.request.urlretrieve(res["images"][0]["url"], p); return i, p
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, range(3)): print(*r, flush=True)
