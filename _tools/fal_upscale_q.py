"""AI video upscale through the fal queue (for long clips that time out on the sync endpoint)."""
import base64, json, subprocess, sys, time, urllib.request
import os
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
import imageio_ffmpeg
sys.path.insert(0, TOOLS)
from fal_key import KEY
FF = imageio_ffmpeg.get_ffmpeg_exe()
SRC, OUT = sys.argv[1], sys.argv[2]
H = {"Authorization": "Key " + KEY, "Content-Type": "application/json"}
def call(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=H)
    return json.load(urllib.request.urlopen(req, timeout=120))
uri = "data:video/mp4;base64," + base64.b64encode(open(SRC, "rb").read()).decode()
job = call("https://queue.fal.run/fal-ai/seedvr/upscale/video", {"video_url": uri, "upscale_factor": 2})
for _ in range(240):
    st = call(job["status_url"])
    if st.get("status") == "COMPLETED": break
    time.sleep(10)
res = call(job["response_url"])
urllib.request.urlretrieve(res["video"]["url"], OUT)
o = subprocess.run([FF, "-hide_banner", "-i", OUT], capture_output=True, text=True).stderr
print(OUT, [l.strip() for l in o.splitlines() if "Video:" in l])
