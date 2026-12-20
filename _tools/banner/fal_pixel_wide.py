"""Zoom-out recompose of the pixel cover so the whole scene fits a very wide, low strip."""
import base64, json, os, sys, urllib.request, urllib.error
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(TOOLS))
from fal_key import KEY
SRC = TOOLS + "/out/pixel3/text_b.png"; OUT = TOOLS + "/out/pixel4"; os.makedirs(OUT, exist_ok=True)
uri = "data:image/png;base64," + base64.b64encode(open(SRC, "rb").read()).decode()
P = ("Zoom the camera out on this exact pixel-art scene so it becomes a very wide, low panoramic banner. Everything gets "
     "smaller and sits in one horizontal band through the middle of the image: the girl with cat-ear headphones at her "
     "desk with monitor, rainbow keyboard, mug, succulent and glowing PC tower, the flame behind her, the window with the "
     "sunset city on the left, and the pixel text 'Good Games' / 'Better Vibes' on the right in the same blocky pixel font "
     "and colors. Extend the room naturally on both sides with matching details (shelves with books, plants, neon gamepad, "
     "cat beanbag, string lights). Above and below that band: only plain dark purple wall with tiny stars at the top and "
     "dark floor at the bottom, no objects. Same 16-bit pixel-art style, same palette, crisp square pixels, same character "
     "design and face.")
def run(i):
    body = {"prompt": P, "image_urls": [uri], "num_images": 1, "aspect_ratio": "21:9", "output_format": "png", "resolution": "2K"}
    req = urllib.request.Request("https://fal.run/fal-ai/nano-banana-pro/edit", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Key " + KEY, "Content-Type": "application/json"})
    try: res = json.load(urllib.request.urlopen(req, timeout=400))
    except urllib.error.HTTPError as e: return i, "HTTP %s %s" % (e.code, e.read()[:200].decode(errors="replace"))
    p = f"{OUT}/wide_{i}.png"; urllib.request.urlretrieve(res["images"][0]["url"], p); return i, p
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, range(3)): print(*r, flush=True)
