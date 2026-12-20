"""New pixel-art cover from a text description of the original banner (no image input)."""
import json, os, sys, urllib.request, urllib.error
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(TOOLS))
from fal_key import KEY
OUT = TOOLS + "/out/pixel2"; os.makedirs(OUT, exist_ok=True)
P = ("Pixel art banner, 16-bit indie game style, crisp square pixels, clean outlines, no blur. Cozy gamer room at "
     "night, deep purple walls with tiny stars, neon magenta glow, warm orange light. Centre-left: cute girl with long "
     "wavy dark-brown hair, purple cat-ear headphones, black sweater, gold necklace, sitting in a purple gaming chair at "
     "a wooden desk, facing us, smiling; glowing purple monitor, rainbow RGB keyboard, mug, small succulent, PC tower "
     "with three glowing purple fans. Behind her a big stylised orange-and-magenta flame. Left: window with sunset city "
     "skyline, hanging plant, shelf with books and a cat figurine, neon gamepad sign, potted plant, glowing cube lamp. "
     "Right: neon text 'Good Games' in bold white rounded letters, below 'Better Vibes' in bold neon magenta, glowing "
     "underline, small heart, sparkles, neon gamepad icon; shelf with books, cat-shaped beanbag. Wide low panorama.")
JOBS = [
    ("fal-ai/nano-banana-pro", "nbpro", {"prompt": P, "num_images": 2, "aspect_ratio": "21:9", "output_format": "png", "resolution": "2K"}),
    ("fal-ai/ideogram/v3", "ideogram", {"prompt": P, "image_size": {"width": 1568, "height": 672}, "num_images": 2,
                                        "rendering_speed": "QUALITY", "style": "DESIGN"}),
    ("fal-ai/recraft/v3/text-to-image", "recraft", {"prompt": P, "image_size": {"width": 2048, "height": 878},
                                                    "style": "digital_illustration/pixel_art"}),
]
def run(job):
    model, tag, body = job
    req = urllib.request.Request("https://fal.run/" + model, data=json.dumps(body).encode(),
                                 headers={"Authorization": "Key " + KEY, "Content-Type": "application/json"})
    try: res = json.load(urllib.request.urlopen(req, timeout=400))
    except urllib.error.HTTPError as e: return tag, "HTTP %s %s" % (e.code, e.read()[:250].decode(errors="replace"))
    out = []
    for i, im in enumerate(res.get("images", [])):
        p = f"{OUT}/{tag}_{i+1}.png"; urllib.request.urlretrieve(im["url"], p); out.append((os.path.basename(p), Image.open(p).size))
    return tag, out
print(len(P))
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, JOBS): print(*r, flush=True)
