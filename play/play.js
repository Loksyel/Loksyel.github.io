/* "Try the effect" block of the portfolio: click -> a particle flies there along a random arc.
   Visitor version of the particle editor (no settings, only the four styles). PixiJS 7 + @pixi/particle-emitter 5. */
const { Application, Container, Graphics, Mesh, Sprite, SimpleRope, Texture, Point, BLEND_MODES } = PIXI;
const { Emitter, upgradeConfig } = PIXI.particles;
const $ = id => document.getElementById(id);

// ---------- textures (white, tinted by the config) ----------
function draw(w, h, fn) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  fn(c.getContext('2d'), w, h);
  return c;
}
function radial(g, r, stops) {
  const f = g.createRadialGradient(r, r, 0, r, r, r);
  stops.forEach(([p, a]) => f.addColorStop(p, `rgba(255,255,255,${a})`));
  g.fillStyle = f;
  g.fillRect(0, 0, r * 2, r * 2);
}
const art = {
  glow: draw(64, 64, g => radial(g, 32, [[0, 1], [0.25, 0.7], [0.6, 0.18], [1, 0]])),
  spark: draw(64, 64, g => radial(g, 32, [[0, 1], [0.12, 1], [0.22, 0.35], [0.5, 0.06], [1, 0]])),
  ribbon: draw(256, 64, (g, w, h) => {           // left = end of the tail, right = head
    for (let x = 0; x < w; x++) {
      const k = x / (w - 1), half = Math.max(1, h / 2 * k);
      const f = g.createLinearGradient(0, h / 2 - half, 0, h / 2 + half);
      f.addColorStop(0, 'rgba(255,255,255,0)');
      f.addColorStop(0.5, `rgba(255,255,255,${(k * k * 0.9).toFixed(3)})`);
      f.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = f;
      g.fillRect(x, 0, 1, h);
    }
  }),
};
const tex = Object.fromEntries(Object.entries(art).map(([k, c]) => [k, Texture.from(c)]));
for (const k in TEXTURES) tex[k] = Texture.from(TEXTURES[k]);

// ---------- settings ----------
// `cfg` uses the JSON format of the Pixi Particles Editor
const base = () => ({
  alpha: { start: 1, end: 0 },
  scale: { start: 0.45, end: 0, minimumScaleMultiplier: 0.4 },
  color: { start: '#fff1a8', end: '#ff8a00' },
  speed: { start: 45, end: 8, minimumSpeedMultiplier: 0.2 },
  acceleration: { x: 0, y: 0 },
  maxSpeed: 0,
  startRotation: { min: 0, max: 360 },
  noRotation: false,
  rotationSpeed: { min: -90, max: 90 },
  lifetime: { min: 0.3, max: 0.6 },
  blendMode: 'add',
  frequency: 0.004,
  emitterLifetime: -1,
  maxParticles: 1000,
  pos: { x: 0, y: 0 },
  addAtBack: false,
  spawnType: 'circle',
  spawnCircle: { x: 0, y: 0, r: 5 },
});
const PRESETS = {
  Gold:  { tex: 'spark', c0: '#fff1a8', c1: '#ff8a00', life: 0.6, rate: 250, size: 0.55, spread: 45, ribbon: 30 },
  Magic: { tex: 'sparkle',  c0: '#ffffff', c1: '#c23bff', life: 0.8, rate: 140, size: 0.5,  spread: 60, ribbon: 24 },
  Ice:   { tex: 'glow',  c0: '#ffffff', c1: '#2aa8ff', life: 0.7, rate: 220, size: 0.45, spread: 25, ribbon: 40 },
  Fire:  { tex: 'glow',  c0: '#ffe27a', c1: '#ff2a00', life: 0.5, rate: 380, size: 0.8,  spread: 70, ribbon: 0 },
};
let cfg = base();
let texName = 'spark';
const flight = { time: 0.75, arc: 0.45, ease: 'inOut', ribbon: 30 };

const DOT = { Gold: '#ffb52e', Magic: '#c86bff', Ice: '#49b8ff', Fire: '#ff5a2a' };
function usePreset(name) {
  const p = PRESETS[name];
  cfg = base();
  texName = p.tex;
  cfg.color = { start: p.c0, end: p.c1 };
  cfg.lifetime = { min: p.life / 2, max: p.life };
  cfg.frequency = 1 / p.rate;
  cfg.scale.start = p.size;
  cfg.speed.start = p.spread;
  cfg.speed.end = p.spread * 0.2;
  flight.ribbon = p.ribbon;
  document.querySelectorAll('#presets button').forEach(b => b.setAttribute('aria-pressed', b.textContent === name));
}

// ---------- stone tiles ----------
const GLYPHS = [                             // carved symbols in a 100x100 box
  'M50 8 L61 37 L92 39 L68 59 L76 90 L50 72 L24 90 L32 59 L8 39 L39 37 Z',                          // star
  'M12 78 L6 28 L30 48 L50 16 L70 48 L94 28 L88 78 Z M14 84 H86 V92 H14 Z',                         // crown
  'M28 14 H72 L94 40 L50 92 L6 40 Z',                                                               // gem
  'M66 10 A42 42 0 1 0 90 66 A34 34 0 0 1 66 10 Z',                                                 // moon
  'M50 90 C8 60 4 38 12 24 C22 8 42 12 50 28 C58 12 78 8 88 24 C96 38 92 60 50 90 Z',               // heart
  'M58 4 L20 56 H46 L38 96 L80 40 H54 Z',                                                           // bolt
  'M50 6 C54 34 66 46 94 50 C66 54 54 66 50 94 C46 66 34 54 6 50 C34 46 46 34 50 6 Z',              // sparkle
].map(d => new Path2D(d));
const T = 256;                               // tile texture size

function random(seed) {                      // same stones on every visit
  return () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
}
function box(g, inset, r) {
  g.beginPath();
  g.roundRect(inset, inset, T - inset * 2, T - inset * 2, r);
}
function glyphSpace(g, glyph, dx, dy) {
  g.translate(T / 2 + dx, T / 2 + dy);
  g.scale(1.22, 1.22);
  g.translate(-50, -50);
  g.fill(glyph);
}
function stone(glyph, rnd) {
  return draw(T, T, g => {
    g.save();
    box(g, 5, 34); g.clip();
    const base = g.createLinearGradient(0, 0, T * 0.4, T);
    const shade = (rnd() - 0.5) * 9;
    base.addColorStop(0, `hsl(${262 + rnd() * 10} 34% ${39 + shade}%)`);
    base.addColorStop(1, `hsl(${255 + rnd() * 10} 42% ${22 + shade}%)`);
    g.fillStyle = base;
    g.fillRect(0, 0, T, T);
    for (let i = 0; i < 26; i++) {           // big soft stains
      const x = rnd() * T, y = rnd() * T, r = 18 + rnd() * 52, dark = rnd() < 0.55;
      const f = g.createRadialGradient(x, y, 0, x, y, r);
      f.addColorStop(0, dark ? 'rgba(20,6,48,.20)' : 'rgba(190,160,255,.10)');
      f.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = f;
      g.fillRect(x - r, y - r, r * 2, r * 2);
    }
    for (let i = 0; i < 1500; i++) {         // grain
      g.fillStyle = rnd() < 0.5 ? `rgba(12,3,32,${0.08 + rnd() * 0.2})` : `rgba(214,194,255,${0.04 + rnd() * 0.12})`;
      const s = 0.8 + rnd() * 2;
      g.fillRect(rnd() * T, rnd() * T, s, s);
    }
    for (let i = 0; i < 9; i++) {            // pits with a lit lower edge
      const x = 20 + rnd() * (T - 40), y = 20 + rnd() * (T - 40), r = 1.6 + rnd() * 3.6;
      g.fillStyle = 'rgba(205,180,255,.22)';
      g.beginPath(); g.ellipse(x, y + 1.6, r, r * 0.8, 0, 0, 7); g.fill();
      g.fillStyle = 'rgba(14,4,36,.6)';
      g.beginPath(); g.ellipse(x, y, r, r * 0.8, 0, 0, 7); g.fill();
    }
    for (let c = 0; c < 2; c++) {            // cracks from the edge
      let x = rnd() < 0.5 ? 6 : T - 6, y = 30 + rnd() * (T - 60);
      const to = x < T / 2 ? 1 : -1, pts = [[x, y]];
      for (let i = 0; i < 4 + rnd() * 3; i++) pts.push([x += to * (6 + rnd() * 12), y += (rnd() - 0.5) * 24]);
      [[1.6, 'rgba(205,180,255,.2)'], [0, 'rgba(12,3,32,.7)']].forEach(([o, color]) => {
        g.strokeStyle = color; g.lineWidth = 1.8;
        g.beginPath();
        pts.forEach(([a, b], i) => g[i ? 'lineTo' : 'moveTo'](a, b + o));
        g.stroke();
      });
    }
    g.lineWidth = 12;                        // bevel: light from the top left
    const edge = g.createLinearGradient(0, 0, T, T);
    edge.addColorStop(0, 'rgba(226,205,255,.5)');
    edge.addColorStop(0.45, 'rgba(226,205,255,.05)');
    edge.addColorStop(0.55, 'rgba(8,2,24,.1)');
    edge.addColorStop(1, 'rgba(8,2,24,.7)');
    g.strokeStyle = edge;
    box(g, 9, 31); g.stroke();
    const groove = g.createLinearGradient(0, 0, T, T);   // carved inner frame, lit the other way
    groove.addColorStop(0, 'rgba(8,2,24,.6)');
    groove.addColorStop(1, 'rgba(214,190,255,.32)');
    g.strokeStyle = groove; g.lineWidth = 4;
    box(g, 27, 20); g.stroke();
    g.restore();
    for (const [dx, dy, color] of [[2, 3, 'rgba(218,196,255,.34)'], [-1.5, -2, 'rgba(8,2,24,.75)'], [0, 0, 'rgba(34,15,72,.95)']]) {
      g.save();
      g.fillStyle = color;
      glyphSpace(g, glyph, dx, dy);
      g.restore();
    }
  });
}
function glyphLight(glyph) {
  return draw(T, T, g => {
    for (const blur of [34, 14, 0]) {
      g.save();
      g.shadowColor = '#fff'; g.shadowBlur = blur;
      g.fillStyle = '#fff';
      g.globalAlpha = blur ? 0.5 : 0.9;
      glyphSpace(g, glyph, 0, 0);
      g.restore();
    }
  });
}
const rnd = random(77);
const stones = Array.from({ length: 21 }, (_, i) => Texture.from(stone(GLYPHS[(i * 3 + (i / 7 | 0)) % 7], rnd)));
const lights = GLYPHS.map(p => Texture.from(glyphLight(p)));

// ---------- scene ----------
const app = new Application({ resizeTo: window, background: '#150929', antialias: true,
  resolution: Math.min(devicePixelRatio || 1, 2), autoDensity: true });
$('stage').appendChild(app.view);
app.view.style.touchAction = 'pan-y';        // a finger on the block still scrolls the page
const reels = new Container(), ribbons = new Container(), sparks = new Container(), heads = new Container();
app.stage.addChild(reels, ribbons, sparks, heads);

let tiles = [], zoom = 1;
const last = new Point();
function layout() {
  reels.removeChildren().forEach(t => t.destroy());
  tiles = [];
  zoom = Math.max(0.6, Math.min(1, innerWidth / 800));   // smaller effects on phones
  app.stage.scale.set(zoom);
  const w = innerWidth / zoom, h = innerHeight / zoom, top = 112 / zoom, pad = 18;
  const cols = innerWidth < 560 ? 4 : 7, rows = innerWidth < 560 ? 4 : 3;
  const cell = Math.min((w - pad * 2) / cols, (h - top - pad) / rows);
  const x0 = (w - cell * cols) / 2, y0 = top + (h - top - pad - cell * rows) / 2;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const i = (r * 7 + c) % stones.length, s = cell * 0.95;
    const face = new Sprite(stones[i]), light = new Sprite(lights[(i * 3 + (i / 7 | 0)) % 7]);
    const wash = new Graphics();
    wash.beginFill(0xffffff).drawRoundedRect(s * 0.02, s * 0.02, s * 0.96, s * 0.96, s * 0.13).endFill();
    face.tint = 0xcfc8e0;                    // a bit darker, so the effect stands out
    light.blendMode = wash.blendMode = BLEND_MODES.ADD;
    const t = new Container();
    face.width = face.height = light.width = light.height = s;
    t.addChild(face, wash, light);
    t.position.set(x0 + c * cell + cell * 0.025, y0 + r * cell + cell * 0.025);
    Object.assign(t, { size: s, heat: 0, color: '#fff', wash, light });
    wash.alpha = light.alpha = 0;
    reels.addChild(t);
    tiles.push(t);
  }
  last.set(w / 2, h * 0.9);
}
layout();
addEventListener('resize', () => requestAnimationFrame(layout));

// ---------- flight ----------
const EASE = {
  inOut: t => t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2,
  in: t => t * t,
  out: t => 1 - (1 - t) ** 2,
};
const NODES = 32;
const flights = [], bursts = [];

function glow(texture, size, tint) {
  const s = new Sprite(texture);
  s.anchor.set(0.5);
  s.blendMode = BLEND_MODES.ADD;
  s.tint = tint;
  s.width = s.height = size;
  return s;
}

// SimpleRope always takes its thickness from the texture height; this one has its own `thick`
class Ribbon extends SimpleRope {
  _render(renderer) {
    this.geometry._width = this.thick;
    this.geometry.update();
    Mesh.prototype._render.call(this, renderer);
  }
}

function launch(bx, by) {
  const ax = last.x, ay = last.y;
  last.set(bx, by);
  const dx = bx - ax, dy = by - ay;
  const side = (Math.random() < 0.5 ? -1 : 1) * (0.6 + Math.random() * 0.6) * flight.arc * 2;
  const emitter = new Emitter(sparks, upgradeConfig(cfg, [tex[texName]]));
  emitter.updateSpawnPos(ax, ay);
  emitter.resetPositionTracking();           // no streak from 0,0 on the first frame
  emitter.emit = true;

  const head = new Container();
  // a clean glowing ball: wide colored halo, bright body, crisp white core
  const halo = glow(tex.soft, 135, cfg.color.end), body = glow(tex.soft, 74, cfg.color.end);
  halo.alpha = 0.45;
  head.addChild(halo, body, glow(tex.soft, 52, cfg.color.start), glow(tex.soft, 34, 0xffffff));
  head.position.set(ax, ay);
  heads.addChild(head);

  let rope = null;
  const points = Array.from({ length: NODES }, () => new Point(ax, ay));
  if (flight.ribbon > 0) {
    rope = new Ribbon(tex.ribbon, points);
    rope.blendMode = BLEND_MODES.ADD;
    rope.tint = cfg.color.end;
    rope.thick = 1;
    rope.visible = false;
    ribbons.addChild(rope);
  }
  flights.push({ ax, ay, bx, by, cx: ax + dx / 2 - dy * side / 2, cy: ay + dy / 2 + dx * side / 2,
    t: 0, dur: flight.time, ease: EASE[flight.ease], keep: cfg.lifetime.max * 0.7,
    emitter, head, rope, points, trail: [], clock: 0, width: flight.ribbon, color: { ...cfg.color } });
}

function land(f) {
  f.emitter.emit = false;                    // stop spawning; the tail fades out by itself
  f.head.destroy({ children: true });
  f.head = null;
  f.landed = f.clock;
  // impact: soft flash, turning rays, a thin ring, quick sparks and slow twinkles that hang in the air
  const { start, end } = f.color;
  const spray = (texture, count, size, speed, life, spin) => {
    const c = base();
    c.color = { start, end };
    c.scale = { start: size, end: 0, minimumScaleMultiplier: 0.35 };
    c.speed = { start: speed, end: speed * 0.03, minimumSpeedMultiplier: 0.25 };
    c.lifetime = { min: life * 0.5, max: life };
    c.rotationSpeed = { min: -spin, max: spin };
    c.frequency = 0.1; c.particlesPerWave = count; c.emitterLifetime = 0.15;   // lifetime must be longer than frequency, or nothing is spawned
    c.pos = { x: f.bx, y: f.by };
    const e = new Emitter(sparks, upgradeConfig(c, [texture]));
    e.emit = true;
    return e;
  };
  const layer = new Container();
  layer.position.set(f.bx, f.by);
  const flash = glow(tex.soft, 1, start), rays = glow(tex.shine, 1, start),
    rays2 = glow(tex.shine, 1, end), ring = glow(tex.ring, 1, end);
  rays2.rotation = 0.5;
  layer.addChild(rays2, rays, ring, flash);
  heads.addChild(layer);
  bursts.push({ layer, flash, rays, rays2, ring, t: 0,
    emitters: [spray(tex.soft, 26, 0.16, 380, 0.6, 0), spray(tex.sparkle, 14, 0.42, 190, 1.3, 120)] });
  const hit = tiles.find(t => f.bx >= t.x && f.bx <= t.x + t.size && f.by >= t.y && f.by <= t.y + t.size);
  if (hit) { hit.heat = 1; hit.color = f.color.end; }
}

function updateRope(f) {
  const tr = f.trail;
  while (tr.length && f.clock - tr[0].time > f.keep) tr.shift();
  let len = 0;
  for (let i = 1; i < tr.length; i++) len += Math.hypot(tr[i].x - tr[i - 1].x, tr[i].y - tr[i - 1].y);
  f.rope.visible = len > 6;
  if (!f.rope.visible) return;
  // after landing the ribbon gets thinner and fades, so its end never looks cut off
  const rest = f.head ? 1 : Math.max(0, 1 - (f.clock - f.landed) / f.keep);
  f.rope.alpha = rest;
  f.rope.thick = Math.min(f.width * rest, len * 0.3);
  // spread the rope nodes evenly along the travelled path
  let i = 1, walked = 0;
  for (let n = 0; n < NODES; n++) {
    const target = len * n / (NODES - 1);
    let seg = Math.hypot(tr[i].x - tr[i - 1].x, tr[i].y - tr[i - 1].y);
    while (walked + seg < target && i < tr.length - 1) {
      walked += seg;
      i++;
      seg = Math.hypot(tr[i].x - tr[i - 1].x, tr[i].y - tr[i - 1].y);
    }
    const k = seg ? Math.min(1, (target - walked) / seg) : 0;
    f.points[n].set(tr[i - 1].x + (tr[i].x - tr[i - 1].x) * k, tr[i - 1].y + (tr[i].y - tr[i - 1].y) * k);
  }
}

// plays by itself until the visitor clicks; starts again after 12 s without clicks
let auto = !matchMedia('(prefers-reduced-motion: reduce)').matches, autoWait = 0.4, idle = 0;
const autoAllowed = auto;
function step(dt) {
  if (!auto && autoAllowed && (idle += dt) > 12) auto = true;
  if (auto && (autoWait -= dt) <= 0) {
    autoWait = flight.time + 0.7;
    const t = tiles[Math.floor(Math.random() * tiles.length)];
    launch(t.x + t.size / 2, t.y + t.size / 2);
  }
  for (let n = flights.length - 1; n >= 0; n--) {
    const f = flights[n];
    f.clock += dt;
    if (f.head) {
      f.t = Math.min(1, f.t + dt / f.dur);
      const k = f.ease(f.t), m = 1 - k;
      const x = m * m * f.ax + 2 * m * k * f.cx + k * k * f.bx;
      const y = m * m * f.ay + 2 * m * k * f.cy + k * k * f.by;
      f.head.position.set(x, y);
      f.head.scale.set(1 + Math.sin(f.clock * 22) * 0.08);
      f.emitter.updateSpawnPos(x, y);
      f.trail.push({ x, y, time: f.clock });
    }
    f.emitter.update(dt);
    if (f.rope) updateRope(f);
    if (f.head && f.t >= 1) land(f);
    if (!f.head && !f.emitter.particleCount && !(f.rope && f.rope.visible)) {
      f.emitter.destroy();
      if (f.rope) f.rope.destroy();
      flights.splice(n, 1);
    }
  }
  for (let n = bursts.length - 1; n >= 0; n--) {
    const b = bursts[n];
    b.t += dt;
    b.emitters.forEach(e => e.update(dt));
    const at = d => Math.min(1, b.t / d), pop = k => 1 - (1 - k) ** 4;
    const size = (s, v) => { s.width = s.height = v; };
    size(b.flash, 60 + 90 * pop(at(0.25)));
    b.flash.alpha = (1 - at(0.3)) ** 2;
    size(b.rays, 60 + 120 * pop(at(0.4)));
    size(b.rays2, 60 + 190 * pop(at(0.5)));
    b.rays.rotation += dt * 0.9;
    b.rays2.rotation -= dt * 0.6;
    b.rays.alpha = 0.8 * (1 - at(0.42)) ** 1.5;
    b.rays2.alpha = 0.4 * (1 - at(0.55)) ** 2;
    size(b.ring, 40 + 210 * pop(at(0.6)));
    b.ring.alpha = 0.38 * (1 - at(0.45)) ** 1.5;
    if (b.t >= 0.9 && b.emitters.every(e => !e.particleCount)) {
      b.emitters.forEach(e => e.destroy());
      b.layer.destroy({ children: true });
      bursts.splice(n, 1);
    }
  }
  for (const t of tiles) {
    t.heat = Math.max(0, t.heat - dt * 0.9);
    t.wash.tint = t.light.tint = t.color;
    t.wash.alpha = 0.3 * t.heat ** 2;
    t.light.alpha = Math.min(1, t.heat * 1.4);
  }
}
app.ticker.add(() => step(Math.min(app.ticker.elapsedMS / 1000, 0.05)));

// no work while the block is off screen
new IntersectionObserver(([e]) => app.ticker[e.isIntersecting ? 'start' : 'stop']()).observe($('stage'));

// ---------- controls ----------
app.view.addEventListener('click', e => {    // click, not pointerdown: scrolling must not launch anything
  auto = false;
  idle = 0;
  if (flights.length < 12) launch(e.clientX / zoom, e.clientY / zoom);
});
for (const name in PRESETS) {
  const b = document.createElement('button');
  b.textContent = name;
  b.style.setProperty('--c', DOT[name]);
  b.onclick = () => { usePreset(name); autoWait = 0; };
  $('presets').appendChild(b);
}
usePreset('Gold');
