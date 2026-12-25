# Portfolio site: loksyel.github.io

Personal portfolio of Anastasiia Gromova, Senior Technical Animator (Spine, UI, VFX for games).
Static site, published with GitHub Pages from this repo (`main`, root). The owner pushes from GitHub Desktop under the personal account **Loksyel**. Never push, publish or change repo settings without being asked.

## Structure

| Path | What |
|---|---|
| `index.html` | **Generated.** Never edit by hand; edit `_tools/site_template.html` or `_tools/build_site.py` and rebuild. |
| `img/` | Banner (`hero.jpg` desktop, `hero_s.jpg` phone), game covers, tool icons. |
| `media/<group>/` | Web copies of clips (`.mp4`) + posters (`.jpg`), `media/manifest.json` (written by `site_media.py`). |
| `media/reel/` | Light 360p previews for the drifting showreel + `reel.json`. |
| `play/` | Interactive block "Try the effect" (section `#play`, an iframe loaded lazily): click -> particle with a live trail, four styles, carved stone tiles drawn in code. PixiJS 7 + `@pixi/particle-emitter` 5. Edit `play/play.js`, then run `build_site.py` (it updates the `?v=`). The full editor with settings is in `D:\My Work\_personal-knowledge\slot-games\trail-demo`. |
| `_tools/site_template.html` | Page template: all CSS/JS, texts (hero, About), placeholders `{{REEL}} {{ANIM}} {{GAMES}} {{MORE}}`. |
| `_tools/build_site.py` | Builds `index.html`: lists of games and animation groups with clip titles, which groups are on top, cache-busting `?v=mtime`. |
| `_tools/site_media.py` | Encodes every source clip to `media/` (H.264 crf 24, ≤1280 px, 30 fps, no audio) + poster. List `ITEMS` = (group, name, source path, poster time). Skips clips whose mp4 exists; delete the mp4 to re-encode. |
| `_tools/site_reel.py` | Showreel previews; list `REEL`. |
| `_tools/range_server.py` | Local preview server with HTTP Range (video seeking needs it). |
| `_tools/fal_upscale_q.py` | AI ×2 upscale of a clip via fal.ai SeedVR (queue endpoint): `python fal_upscale_q.py <src.mp4> <out.mp4>`. |
| `_tools/build_pdf.py`, `_tools/pdf/` | About-me PDF: source HTML + headless Chrome print into `cv/`. |
| `_tools/fal_key.py` | Reads the fal key from the private key file in the home folder (`KEY_NAME`). Never print the key. |
| `_tools/banner/` | Scripts that generated the pixel-art banner (text → image → pixel lettering → wide zoom-out → simplified variants). Chosen: `out/pixel4/wide_1.png`, cropped to 3168×620 for `hero.jpg`. |
| `_tools/upscale/`, `_tools/banner/out/` | Heavy working files, kept on disk only (gitignored). |

Source videos/GIFs live outside the repo: `D:\My Work\portfolio\PortfolioArtifact\Video\` (Games, Story, Other, Behance).

## Commands (run from the repo root)
- Preview: `python _tools/range_server.py .` → http://127.0.0.1:8766/ (use this, not `python -m http.server`: seeking breaks without Range).
- New/changed clips: `python _tools/site_media.py`, then `python _tools/build_site.py`.
- Showreel changed: `python _tools/site_reel.py`, then `build_site.py`.
- Text/CSS changed: edit `site_template.html`, then `build_site.py`.
- Windows: set `PYTHONIOENCODING=utf-8`. Needs Python with `Pillow` and `imageio-ffmpeg`.

## Adding a new work (the usual flow)
1. Look at the file first (ffprobe + a few frames). GIF screen recordings often carry a **"Bandisoft.com" watermark** top-left (~y 6–20 px) and sometimes a thin border line: crop the top ~20–24 px (and a few px at the sides), never paint over.
2. Low-res or dithered sources (≲1000 px, GIF noise): crop to mp4 (crf 12), then `fal_upscale_q.py` ×2 into `_tools/upscale/<name>_seedvr.mp4` and use that as the source. Clean 1080p+ sources need no upscale.
3. Give source files clear names in the source folder (e.g. `Interior_greenhouse_1.gif`), add the item to `ITEMS` in `site_media.py`, the clip + title to `build_site.py`, run both scripts, check in the browser.
4. If the owner also wants a GIF next to the source: palette GIF, 720 px wide, 30 fps, loop.

## Content rules (decided with the owner)
- Visual-first, few texts. English on the site. No address or phone.
- The 2-page "About me" PDF is built from `_tools/pdf/cv.html` (thumbnails in `_tools/pdf/thumbs/`) by `python _tools/build_pdf.py` straight into `cv/Anastasiia_Gromova_Portfolio.pdf`, which the "About me · PDF" button in About opens in a new tab. To change the PDF: edit `cv.html`, run `build_pdf.py`, commit and push. Keep its texts in sync with About on the site. `_tools/pdf/portfolio.html` is an older 7-page layout (not used).
- Header: "Senior Technical Animator", one lead line. Do not stress one engine ("integrated into any engine"); no "tech lead" in the header.
- About: one short AI line in the same voice as the bio (no deep detail, no specific AI vendor names).
- Animation section on top: Video stories, Plot twist (girl with phone and book: she gets a message that her friends are taken hostage; not "Girl", not "Cozy"), then one full-width **Characters** block (main heroes PenPen, Irva, Margot in the first row; Grandma, Businesswoman and Gnome as titled sub-groups under them). "More animation" (below Games) is only non-character work: cats, slot, interiors, room repair, FX. Do not move groups up or down unless asked.
- **3D animation** is its own section (`#anim3d`, list `ANIM3D` in `build_site.py`) right after Games (owner's choice, not above it): one clip, max 400 px wide on desktop, the robot (idle, jump, idle). Source and Blender scenes: `D:\My Work\portfolio\3D\` (`Robot_post_square.mp4`, 1:1; `RobotAnimation_square.blend` holds camera, light and the blended clip order). `robot_jump` stays at 60 fps and is in `HQ` (better quality, full-size poster).
- Texts say 2D and 3D (Spine, Blender); the 3D robot is a personal project, so all jobs, freelance included, stay 2D.
- Related clips are grouped visibly side by side; never hide them in tabs or "show more".
- Games section note: animation and effects were made and integrated by the owner.
- Clip edits: cut only in calm moments (never mid-animation, never inside one open popup, let transitions finish), no speed-up, keep clips short, no idle-only popups.
- Released Burny Games resources may be used in the portfolio (agreed with the company, owner's word 2026-12-22).
- Banner: on hold ("don't touch the banner") unless the owner asks.

- Tab icon `favicon.ico` (+ `img/icon-192.png`, `img/apple-touch-icon.png`) is her face from the banner; link preview image for messengers/LinkedIn is `img/og.jpg` (1200×630 banner crop). Both cut from `_tools/banner/out/pixel4/wide_1.png`.

- Phones: card previews use light copies `media/<group>/<name>_m.mp4` (long side 640, written by `site_media.py` next to each clip; the viewer still plays the full clip). On touch screens at most 2 card previews play at once; the showreel plays only clips inside the strip and pauses when scrolled away. No fixed background or blur under the menu on touch screens (they made scrolling stutter on weak phones).

## Recording game clips in Unity (Video Solitaire, 2026-12)
- Unity Recorder in Constant 60 fps mode advances game time 1/60 s per frame, but most of the game's particle systems use *unscaled* (real) time, so when the editor renders slower than 60 fps they play sped up in the video. Before recording, in Play Mode, hook `Canvas.willRenderCanvases` and set `main.useUnscaledTime = false` on every scene ParticleSystem each frame (runtime only, never on prefab assets). Do the same for Animators: set `updateMode = AnimatorUpdateMode.Normal` on every scene Animator in the same callback; the combo labels (Amazing/Incredible/Unstoppable, `StreakWidget.prefab`) use an Unscaled Time Animator and otherwise flash for ~0.1 s in the video.
- The Recorder's movie encoder crashed Unity on low RAM; record a JPEG frame sequence (ImageRecorderSettings, 60 fps) and assemble it with ffmpeg instead.
- Keep `vs_gameplay` and `vs_combos` at 60 fps on the site (`FPS60` in `site_media.py`).
- Unfocused editor does not tick: turn on auto-tick / Run In Background before Play Mode.
- Turn ads off with the game's cheats before recording and restore them after.

## Gotchas
- `site_media.py` rewrites every poster on each run; a browser that loaded the page mid-run can cache a broken poster (fix: hard refresh, or touch the jpg and rebuild).
- Cache-busting uses file mtimes, so after replacing a media file just rebuild; users may still need Ctrl+F5.
- The phone layout switches at 600 px; the phone banner is `hero_s.jpg`.
