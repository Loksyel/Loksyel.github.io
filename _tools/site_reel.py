"""Small looping previews for the drifting showreel strip (height 360, no audio)."""
import json
import os
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
import subprocess
from concurrent.futures import ThreadPoolExecutor

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
SITE = os.path.dirname(TOOLS)
M = json.load(open(f"{SITE}/media/manifest.json"))
REEL = ["story_boat", "jl_race_finish", "witch", "girl_phone", "jl_star_trail_stage", "story_magic", "gnome_1",
        "vs_chapter_piece", "cats_dance", "jl_big_match", "story_football", "win_big_to_mega", "girl_book",
        "jl_star_trail_start"]
os.makedirs(f"{SITE}/media/reel", exist_ok=True)


def enc(k):
    src = f"{SITE}/{M[k]['src']}"
    out = f"{SITE}/media/reel/{k}.mp4"
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-an",
                    "-vf", "scale=-2:360:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "27", "-profile:v", "high", "-level", "4.0", "-movflags", "+faststart", out], check=True)
    return k, round(os.path.getsize(out) / 1e6, 2)


with ThreadPoolExecutor(4) as ex:
    res = dict(ex.map(enc, REEL))
json.dump(REEL, open(f"{SITE}/media/reel/reel.json", "w"))
print(res, "total MB", round(sum(res.values()), 1))
