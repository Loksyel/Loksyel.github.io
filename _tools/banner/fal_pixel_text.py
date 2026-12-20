"""Redraw only the slogan of the chosen cover as pixel-art lettering (nano-banana-pro edit)."""
import base64, json, os, sys, urllib.request, urllib.error
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(TOOLS))
from fal_key import KEY
SRC = TOOLS + "/out/pixel2/nbpro_2.png"; OUT = TOOLS + "/out/pixel3"; os.makedirs(OUT, exist_ok=True)
uri = "data:image/png;base64," + base64.b64encode(open(SRC, "rb").read()).decode()
BASE = ("Keep the whole image exactly the same: same girl, room, objects, colors, composition and framing. Change ONLY "
        "the text 'Good Games' and 'Better Vibes': redraw it as true pixel-art lettering that matches the 16-bit pixel "
        "style of the scene, built from crisp square pixels on the same pixel grid as the art, no smooth vector curves, "
        "no anti-aliasing. Same spelling, same position and roughly the same size. ")
VAR = {
    "a": "'Good Games' in chunky white pixel font with a dark purple pixel outline and a soft magenta pixel glow; "
         "'Better Vibes' in bright neon magenta pixel font with a pixel glow; keep the pixel underline.",
    "b": "Arcade game title style: bold blocky pixel letters, 'Good Games' white with a 2-pixel dark purple outline and "
         "a pixel drop shadow, 'Better Vibes' hot pink to magenta stepped pixel gradient, small pixel sparkles around.",
    "c": "Neon sign made of pixels: letters drawn as pixel neon tubes, 'Good Games' white-pink, 'Better Vibes' magenta, "
         "glow done with dithered pixels, keep the pixel underline.",
}
def run(kv):
    k, v = kv
    body = {"prompt": BASE + v, "image_urls": [uri], "num_images": 1, "aspect_ratio": "21:9", "output_format": "png", "resolution": "2K"}
    req = urllib.request.Request("https://fal.run/fal-ai/nano-banana-pro/edit", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Key " + KEY, "Content-Type": "application/json"})
    try: res = json.load(urllib.request.urlopen(req, timeout=400))
    except urllib.error.HTTPError as e: return k, "HTTP %s %s" % (e.code, e.read()[:200].decode(errors="replace"))
    p = f"{OUT}/text_{k}.png"; urllib.request.urlretrieve(res["images"][0]["url"], p); return k, p
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, VAR.items()): print(*r, flush=True)
