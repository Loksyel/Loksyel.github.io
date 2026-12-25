"""Encodes every portfolio clip into a light web copy for the site (H.264, no audio, <=1280 px, 30 fps, level 4.1)
plus a poster jpg. Writes site/media/manifest.json that build_site.py reads."""
import json
import os
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
V = "D:/My Work/portfolio/PortfolioArtifact/Video"
G = V + "/Games"
SITE = os.path.dirname(TOOLS)
MEDIA = SITE + "/media"

# (group id, out name, source, poster time or None for 40 %)
ITEMS = [
    # JigLive
    ("jl", "jl_gameplay", G + "/JL/Gameplay/JL_gameplay.mp4", 12),
    ("jl", "jl_big_match", G + "/JL/BigMatch/JL_big_match.mp4", None),
    ("jl", "jl_level_complete", G + "/JL/Win/JL_level_complete.mp4", 8),
    ("jl", "jl_chapter_complete", G + "/JL/Chapter/JL_chapter_complete.mp4", 4.5),
    ("jl", "jl_race_start", G + "/JL/Race/JL_race_start.mp4", 0.5),
    # off (owner removed it 2026-12-21): ("jl", "jl_race_progress", G + "/JL/Race/JL_race_progress.mp4", 5),
    ("jl", "jl_race_finish", G + "/JL/Race/JL_race_finish.mp4", 7),
    ("jl", "jl_star_trail_start", G + "/JL/StarTrail/JL_star_trail_start.mp4", 1),
    ("jl", "jl_star_trail_stage", G + "/JL/StarTrail/JL_star_trail_stage.mp4", 4),
    ("jl", "jl_tournament", G + "/JL/Tournament/JL_tournament.mp4", 6),
    ("jl", "jl_story", G + "/JL/Story/JL_story.mp4", 3),
    # ("jl", "jl_daily", G + "/JL/Daily/JL_daily.mp4", 2.5),  # off (owner removed it 2026-12-21)
    ("jl", "jl_daily_month", G + "/JL/Daily/JL_daily_month.mp4", 32),
    ("jl", "jl_special_bw", G + "/JL/SpecialBW/JL_special_bw.mp4", 5),
    ("jl", "jl_profile", G + "/JL/PlayerProfile/JL_profile.mp4", 4),
    ("jl", "jl_daily_rewards", G + "/JL/DailyRewards/JL_daily_rewards.mp4", 2.5),
    ("jl", "jl_special_deal", G + "/JL/SpecialDeal/JL_special_deal.mp4", None),
    ("jl", "jl_no_ads", G + "/JL/NoAds/JL_no_ads.mp4", 2),
    # Video Solitaire
    # VS re-recorded 2026-12 in real time, 30 fps (Constant), 1080x2340 at 50 Mbit/s; gameplay has the bot pauses cut (C:/vsrec/dense_cut.py)
    ("vs", "vs_gameplay", G + "/VS/Gameplay/VS_level_start.mp4", 6),
    ("vs", "vs_combos", G + "/VS/Combos/VS_combos.mp4", 1.6),
    ("vs", "vs_win", G + "/VS/Win/VS_win_popup.mp4", 2.5),
    # off (owner removed it 2026-12-21): ("vs", "vs_chapter_piece", G + "/VS/Chapter/VS_chapter_piece.mp4", 2),
    ("vs", "vs_chapter_complete", G + "/VS/Chapter/VS_chapter_complete.mp4", 5.5),
    # Colorwood Hexa
    ("ch", "ch_gameplay", G + "/ColorwoodHexa/CH_gameplay.mp4", None),
    ("ch", "ch_wheel", G + "/ColorwoodHexa/CH_wheel.mp4", None),
    ("ch", "ch_hand", G + "/ColorwoodHexa/CH_hand.mp4", None),
    ("ch", "ch_portal", G + "/ColorwoodHexa/CH_portal.mp4", None),
    ("ch", "ch_win", G + "/ColorwoodHexa/CH_win.mp4", None),
    # off (not on the site): ("ch", "ch_map", G + "/ColorwoodHexa/CH_map.mp4", None),
    ("ch", "ch_lives_popup", G + "/ColorwoodHexa/CH_lives_popup.mp4", None),
    ("ch", "ch_shop", G + "/ColorwoodHexa/CH_shop.mp4", None),
    # Colorwood Blocks (owner's screen recordings, cut by C:/vsrec/cwb_cut.py)
    ("cwb", "cwb_stones_yellow", G + "/ColorwoodBlocks/CWB_stones_long.mp4", 20),
    ("cwb", "cwb_stones", G + "/ColorwoodBlocks/CWB_stones.mp4", 9),
    ("cwb", "cwb_flowers", G + "/ColorwoodBlocks/CWB_flowers_grow.mp4", 6),
    ("cwb", "cwb_shape", G + "/ColorwoodBlocks/CWB_shape.mp4", 13),
    ("cwb", "cwb_lobby", G + "/ColorwoodBlocks/CWB_lobby.mp4", 3.5),
    ("cwb", "cwb_win", G + "/ColorwoodBlocks/CWB_win.mp4", 3.5),
    # Ring Words, Word Icons
    ("rw", "rw_gameplay", G + "/RingWords/RW_gameplay.mp4", None),
    ("rw", "rw_complete", G + "/RingWords/RW_complete.mp4", None),
    ("wi", "wi_gameplay", G + "/WordIcons/WI_gameplay.mp4", None),
    # Animation
    ("gnome", "gnome_1", V + "/Behance/Dwarf/01_351e02.mp4", None),
    # off (not on the site): ("gnome", "gnome_2", V + "/Behance/Dwarf/02_b9fb4d.mp4", None),
    ("gnome", "gnome_3", V + "/Behance/Dwarf/03_5b5d08.mp4", None),
    ("girl", "girl_phone", V + "/Story/Girl_Phone.avi", None),
    ("girl", "girl_book", V + "/Story/Girl_book.avi", None),
    ("cats", "cats_dance", TOOLS + "/upscale/cats_seedvr.mp4", None),
    ("cats", "cats_dance_slow", TOOLS + "/upscale/cats_slow_seedvr.mp4", None),
    ("slot", "win_big_start", V + "/Other/big_win-big_start.gif", 1.2),
    ("slot", "win_big_idle", V + "/Other/big_win-big_idle.gif", None),
    ("slot", "win_big_to_mega", V + "/Other/big_win-big_to_mega.gif", 1.2),
    ("slot", "win_mega_idle", V + "/Other/big_win-mega_idle.gif", None),
    ("slot", "win_mega_to_huge", V + "/Other/big_win-mega_to_huge.gif", 1.2),
    ("slot", "win_huge_idle", V + "/Other/big_win-huge_idle (1).gif", None),
    ("slot", "bear_win", V + "/Other/Slot_bear_win.mp4", 1.4),
    ("stories", "story_boat", V + "/Story/IntroBoat_1080х1920_full.mp4", None),
    ("stories", "story_magic", V + "/Story/Magic_1080_1920_with_intro.mp4", None),
    ("stories", "story_football", V + "/Story/footballgirl_1080_1920.mp4", None),
    ("stories", "story_gate", V + "/Story/Packshot_gate_greenhouse.mp4", 4.5),
    ("rooms", "room_13", TOOLS + "/upscale/room13_seedvr.mp4", None),
    ("rooms", "room_14", TOOLS + "/upscale/room14_seedvr.mp4", None),
    ("rooms", "room_17", TOOLS + "/upscale/room17_seedvr.mp4", None),
    ("rooms", "room_tea_blue", TOOLS + "/upscale/room_tea_blue_seedvr.mp4", None),
    ("rooms", "room_green_1", TOOLS + "/upscale/room_green_1_seedvr.mp4", None),
    ("rooms", "room_green_2", TOOLS + "/upscale/room_green_2_seedvr.mp4", None),
    ("repair", "repair_destruction", V + "/Other/All_animation_1_destruction.mp4", None),
    ("repair", "repair_extinguish", V + "/Other/All_animation_2_extinguish.mp4", None),
    ("repair", "repair_ladder", V + "/Other/All_animation_3_ladder_repair.mp4", None),
    ("chars", "witch", V + "/Other/penpen_new.avi", None),
    ("chars", "irva", V + "/Other/Irva.avi", None),
    ("chars", "margot", V + "/Other/Margot.avi", None),
    ("chars", "mandrake", V + "/Other/Sleepy Mandrake.mp4", 8),
    # off (not on the site): ("chars", "grandma_idle", TOOLS + "/upscale/grandma_idle_seedvr.mp4", None),
    ("chars", "grandma_smile", TOOLS + "/upscale/grandma_smile1_seedvr.mp4", 2),
    ("chars", "grandma_lie", TOOLS + "/upscale/grandma_lie1_seedvr.mp4", 2),
    ("chars", "bw_discontent", TOOLS + "/upscale/bw_discontent_seedvr.mp4", None),
    ("chars", "bw_evil_plan", TOOLS + "/upscale/bw_evil_plan_seedvr.mp4", None),
    # 3D (rendered in Blender, scene next to the source)
    ("3d", "robot_jump", "D:/My Work/portfolio/3D/Robot_post_square.mp4", 1),
    ("fx", "fx_ball", TOOLS + "/upscale/ball_seedvr.mp4", None),
    ("fx", "fx_bomb", TOOLS + "/upscale/bomb_seedvr.mp4", None),
]


def probe(src):
    e = subprocess.run([FF, "-i", src], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    h, m, s = re.search(r"Duration: ([\d:.]+)", e).group(1).split(":")
    w, hh = re.search(r"Video: [^\n]*?, (\d{2,5})x(\d{2,5})", e).groups()
    return int(h) * 3600 + int(m) * 60 + float(s), int(w), int(hh)


HQ = {"robot_jump"}  # shown large: lighter compression, full-size poster
FPS60 = {"robot_jump"}  # VS is recorded at 30 fps in real time now (60 fps made the editor slow the game down)  # re-recorded at 60 fps: keep it (smooth particles)


def encode(item):
    group, name, src, poster_t = item
    fps = 60 if name in FPS60 else 30
    dur, w, h = probe(src)
    out_dir = f"{MEDIA}/{group}"
    os.makedirs(out_dir, exist_ok=True)
    mp4, jpg = f"{out_dir}/{name}.mp4", f"{out_dir}/{name}.jpg"
    scale = "scale=-2:'trunc(min(1280,ih)/2)*2'" if h >= w else "scale='trunc(min(1280,iw)/2)*2':-2"
    if not os.path.exists(mp4) or os.path.getsize(mp4) < 10000 or "--force" in sys.argv:  # <10 KB = stub from a failed run
        r = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-an",
                            "-vf", f"{scale}:flags=lanczos,fps={fps},format=yuv420p",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "18" if name in HQ else "24", "-profile:v", "high", "-level", "4.1",
                            "-x264-params", "ref=3", "-movflags", "+faststart", mp4], capture_output=True, text=True)
        if r.returncode:
            return name, "FAILED " + r.stderr[-400:]
    small = f"{out_dir}/{name}_m.mp4"  # light copy for phones: card previews only
    if not os.path.exists(small) or os.path.getsize(small) < 10000 or os.path.getmtime(small) < os.path.getmtime(mp4) or "--force" in sys.argv:
        sc = "scale=-2:'trunc(min(640,ih)/2)*2'" if h >= w else "scale='trunc(min(640,iw)/2)*2':-2"
        r = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", mp4, "-an",
                            "-vf", f"{sc}:flags=lanczos,format=yuv420p",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-profile:v", "main", "-level", "3.1",
                            "-movflags", "+faststart", small], capture_output=True, text=True)
        if r.returncode:
            return name, "FAILED small " + r.stderr[-400:]
    t = poster_t if poster_t is not None else round(dur * 0.4, 2)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", str(min(t, max(0, dur - 0.1))), "-i", src if name in HQ else mp4,
                    "-frames:v", "1", "-vf", f"scale='min({1080 if name in HQ else 720},iw)':-2", "-q:v", "2" if name in HQ else "4", jpg])
    _, ow, oh = probe(mp4)
    return name, {"group": group, "src": f"media/{group}/{name}.mp4", "src_m": f"media/{group}/{name}_m.mp4", "poster": f"media/{group}/{name}.jpg",
                  "w": ow, "h": oh, "dur": round(dur, 1), "mb": round(os.path.getsize(mp4) / 1e6, 2)}


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        res = dict(ex.map(encode, ITEMS))
    bad = {k: v for k, v in res.items() if isinstance(v, str)}
    for k, v in bad.items():
        print(k, v)
    json.dump({k: v for k, v in res.items() if not isinstance(v, str)}, open(f"{MEDIA}/manifest.json", "w"), indent=1)
    print("ok", len(res) - len(bad), "total MB", round(sum(v["mb"] for v in res.values() if not isinstance(v, str)), 1))
