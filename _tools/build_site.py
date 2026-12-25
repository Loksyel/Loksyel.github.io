import re
"""Builds site/index.html from site/media/manifest.json (written by site_media.py)."""
import html
import json
import os
TOOLS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")

SITE = os.path.dirname(TOOLS)
M = json.load(open(f"{SITE}/media/manifest.json"))

GAMES = [
    ("jl", "JigLive", "img/cover_jl.jpg", [
        ("Core loop", [("jl_gameplay", "Level gameplay"), ("jl_big_match", "Big Match combo"),
                       ("jl_level_complete", "Win popup → lobby"), ("jl_chapter_complete", "Chapter complete")]),
        ("Events", [("jl_race_start", "Puzzle Rush · start"),
                    ("jl_race_finish", "Puzzle Rush · 1st place"), ("jl_star_trail_start", "Star Trail · start"),
                    ("jl_star_trail_stage", "Star Trail · reward"), ("jl_tournament", "Tournament · leagues")]),
        ("Modes", [("jl_story", "Story episodes"), ("jl_daily_month", "Daily Challenge complete"), ("jl_special_bw", "Special level · B&W")]),
        ("Meta & offers", [("jl_profile", "Player profile"), ("jl_daily_rewards", "Daily Rewards"),
                           ("jl_special_deal", "Special Deal"), ("jl_no_ads", "Remove Ads")]),
    ]),
    ("vs", "Video Solitaire", "img/cover_vs.jpg", [
        ("Core loop", [("vs_gameplay", "Level start + gameplay"), ("vs_combos", "Combo effects"),
                       ("vs_win", "Win popup → lobby"),
                       ("vs_chapter_complete", "Chapter complete")]),
    ]),
    ("ch", "Colorwood Hexa", "img/cover_ch.jpg", [
        ("", [("ch_gameplay", "Gameplay"), ("ch_wheel", "Bonus wheel"), ("ch_hand", "Tutorial hand"),
              ("ch_portal", "Portal"), ("ch_win", "Win popup → map"), ("ch_lives_popup", "Lives popup"), ("ch_shop", "Shop")]),
    ]),
    ("cwb", "Colorwood Blocks", "img/cover_cwb.jpg", [
        ("", [("cwb_stones_yellow", "Stones"), ("cwb_stones", "Stones → Revive"), ("cwb_flowers", "Flowers"), ("cwb_shape", "Fill the shape"),
              ("cwb_lobby", "Lobby"), ("cwb_win", "Win flow")]),
    ]),
    ("rw", "Word Rings", "img/cover_rw.jpg", [
        ("", [("rw_gameplay", "Gameplay"), ("rw_complete", "Level complete")]),
    ]),
    ("wi", "Word Icons", "img/cover_wi.jpg", [
        ("", [("wi_gameplay", "Gameplay")]),
    ]),
]

ANIM3D = [("robot_jump", "Robot · idle and jump")]

ANIM = [
    ("Video stories", [("story_boat", "Boat"), ("story_magic", "Magic"),
                       ("story_football", "Football"), ("story_gate", "Greenhouse gate")]),
    ("Plot twist", [("girl_book", "Book"), ("girl_phone", "Phone")]),
    ("Characters", [("witch", "PenPen"), ("irva", "Irva"), ("margot", "Margot"), ("mandrake", "Sleepy Mandrake")]),
    ("Grandma · emotions", [("grandma_smile", "Smile"), ("grandma_lie", "Lie")]),
    ("Businesswoman · emotions", [("bw_discontent", "Discontent"), ("bw_evil_plan", "Evil plan")]),
    ("Gnome · Mystery Box", [("gnome_1", "Mystery Box · 1"), ("gnome_3", "Mystery Box · 2")]),
    ("Dancing cats", [("cats_dance", "Dance"), ("cats_dance_slow", "Dance · slow")]),
    ("Slots · Win symbol, Big Win", [("bear_win", "Bear conductor"), ("win_big_start", "Big · start"), ("win_big_idle", "Big · idle"),
                        ("win_big_to_mega", "Big → Mega"), ("win_mega_idle", "Mega · idle"),
                        ("win_mega_to_huge", "Mega → Huge"), ("win_huge_idle", "Huge · idle")]),
    ("Interiors", [("room_13", "Tea house · 1"), ("room_17", "Tea house · 2"), ("room_tea_blue", "Blue tea house"),
                   ("room_green_1", "Greenhouse · 1"), ("room_green_2", "Greenhouse · 2"), ("room_14", "Greenhouse · 3")]),
    ("Room repair", [("repair_destruction", "Destruction"), ("repair_extinguish", "Extinguish"),
                     ("repair_ladder", "Ladder repair")]),
    ("FX", [("fx_ball", "Magic ball"), ("fx_bomb", "Bomb")]),
]

E = html.escape


def card(key, label):
    m = M[key]
    ratio = m["w"] / m["h"]
    return (f'<figure class="card" tabindex="0" data-src="{m["src"]}" data-src-m="{m.get("src_m", m["src"])}" data-title="{E(label)}" '
            f'style="--ar:{m["w"]}/{m["h"]};--r:{m["w"] / m["h"]:.3f}"{" data-wide" if m["w"] / m["h"] > 1.3 else (" data-sq" if m["w"] / m["h"] > 0.75 else "")}>'
            f'<div class="frame"><img src="{m["poster"]}" alt="{E(label)}" loading="lazy" width="{m["w"]}" height="{m["h"]}">'
            f'<span class="play" aria-hidden="true"></span></div>'
            f'<figcaption>{E(label)}</figcaption></figure>'), ratio


def grid(items):
    cards = [card(k, t)[0] for k, t in items if k in M]
    fit = " fit" if any(k == "bear_win" for k, _ in items) else ""  # slots: always one row on wide screens
    return f'<div class="row{fit}">' + "".join(cards) + "</div>" if cards else ""


def group(title, items):
    head = f'<h4 class="sub">{E(title)}</h4>' if title else ""
    return f'<div class="grp">{head}{grid(items)}</div>'


games_html = []
for gid, name, cover, groups in GAMES:
    parts = [f'<article class="game" id="game-{gid}"><header class="game-head">'
             f'<img class="cover" src="{cover}" alt="" loading="lazy"><h3>{E(name)}</h3></header>']
    parts.append('<div class="flow">' + "".join(group(t, it) for t, it in groups) + "</div></article>")
    games_html.append("".join(parts))

FEATURED = ("Video stories", "Plot twist")
# Characters: one full-width block, main heroes first, the other characters as sub-groups under them
CHARS = ("Characters", "Grandma · emotions", "Businesswoman · emotions", "Gnome · Mystery Box")
chars_inner = "".join(group(t, it) for t, it in ANIM if t in CHARS)
chars_html = f'<div class="grp chars"><div class="flow">{chars_inner}</div></div>'
anim_html = ['<div class="flow">' + "".join(group(t, it) for t, it in ANIM if t in FEATURED) + chars_html + "</div>"]
more_html = ['<div class="flow">' + "".join(group(t, it) for t, it in ANIM if t not in FEATURED + CHARS) + "</div>"]
games_html = ['<div class="games">'] + games_html + ["</div>"]

cv = next((f for f in sorted(os.listdir(f"{SITE}/cv")) if f.lower().endswith(".pdf")), None) if os.path.isdir(f"{SITE}/cv") else None
cv_nav = ""  # PDF is offered only in About
cv_about = f'<a class="btn big" href="cv/{cv}" target="_blank" rel="noopener">About me · PDF</a>' if cv else ""

TITLES = {k: t for _, items in ANIM for k, t in items} | dict(ANIM3D)
for _, _, _, groups in GAMES:
    for _, items in groups:
        TITLES.update({k: t for k, t in items})
reel_keys = json.load(open(f"{SITE}/media/reel/reel.json"))
reel_html = ('<div class="reel" aria-label="Showreel"><div class="track">' + "".join(
    f'<button class="ri" data-src="{M[k]["src"]}" data-poster="{M[k]["poster"]}" data-title="{E(TITLES.get(k, k))}" '
    f'style="--r:{M[k]["w"] / M[k]["h"]:.3f}"><video src="media/reel/{k}.mp4" poster="{M[k]["poster"]}" muted loop playsinline '
    f'preload="metadata"></video></button>' for k in reel_keys if k in M) + '</div></div>')

play_v = str(max(int(os.path.getmtime(f"{SITE}/play/{f}")) for f in ("index.html", "play.js", "textures.js")))
page = open(TOOLS + "/site_template.html", encoding="utf-8").read()
page = (page.replace("{{GAMES}}", "\n".join(games_html)).replace("{{ANIM}}", "\n".join(anim_html)).replace("{{ANIM3D}}", f'<div class="flow">{group("", ANIM3D)}</div>').replace("{{REEL}}", reel_html).replace("{{MORE}}", "\n".join(more_html))
        .replace("{{CV_NAV}}", cv_nav).replace("{{CV_ABOUT}}", cv_about)
        .replace("{{PLAY_V}}", play_v))
# cache-busting: every local image/video URL gets ?v=<file mtime>, so browsers fetch new files after a rebuild
def _bust(m):
    url = m.group(2)
    p = os.path.join(SITE, url)
    return f'{m.group(1)}{url}?v={int(os.path.getmtime(p))}' if os.path.isfile(p) else m.group(0)
page = re.sub(r'((?:src|poster|data-src|data-src-m|data-poster)="|url\()((?:img|media)/[^"?)]+)', _bust, page)
open(f"{SITE}/index.html", "w", encoding="utf-8").write(page)
print("index.html", len(page) // 1024, "KB;", "CV:", cv or "none")
