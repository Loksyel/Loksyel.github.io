"""AI video upscale test via fal: tries a few known upscaler endpoints on one clip."""
import base64, json, os, subprocess, sys, urllib.request, urllib.error
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
import imageio_ffmpeg
sys.path.insert(0, TOOLS)
from fal_key import KEY
FF = imageio_ffmpeg.get_ffmpeg_exe()
SRC, TAG = sys.argv[1], sys.argv[2]
OUT = TOOLS + "/upscale"
mp4 = f"{OUT}/{TAG}_src.mp4"
subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", SRC, "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p",
                "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-an", mp4], check=True)
uri = "data:video/mp4;base64," + base64.b64encode(open(mp4, "rb").read()).decode()
JOBS = [("fal-ai/seedvr/upscale/video", {"video_url": uri, "upscale_factor": 2}),
        ("fal-ai/topaz/upscale/video", {"video_url": uri, "upscale_factor": 2})]
for model, body in JOBS[int(sys.argv[3]) if len(sys.argv) > 3 else 0:]:
    req = urllib.request.Request("https://fal.run/" + model, data=json.dumps(body).encode(),
                                 headers={"Authorization": "Key " + KEY, "Content-Type": "application/json"})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=900))
    except urllib.error.HTTPError as e:
        print(model, "HTTP", e.code, e.read()[:300].decode(errors="replace")); continue
    url = (res.get("video") or {}).get("url")
    if not url: print(model, "no video", str(res)[:300]); continue
    p = f"{OUT}/{TAG}_{model.split('/')[1]}.mp4"; urllib.request.urlretrieve(url, p)
    o = subprocess.run([FF, "-hide_banner", "-i", p], capture_output=True, text=True).stderr
    print(model, p, [l.strip() for l in o.splitlines() if "Video:" in l]); break
