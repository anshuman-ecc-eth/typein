// "legal semantics" -- a yellow word on black that flashes white and explodes
// into its own cells.  Throwaway sketch for the optional textmode.js path.
//
// 160x90 cells at 1920x1080 = 12x12 px per cell, so every glyph pixel is a
// 12px block.  The word is rasterised at 320x180 (2x the grid) and box-averaged
// down to 160x90, which gives five coverage levels for the cell fills.
//
// Timeline (38 frames = 2 beats at 95 BPM):
//   0-11  word held
//   12-13 flash white
//   14-35 explosion, per-cell death decides when each block disappears
//   36-37 black

import { textmode } from "/tools/web/node_modules/textmode.js/dist/textmode.esm.js";

const COLS = 160;
const ROWS = 90;
const W = 1920;
const H = 1080;
const TOTAL_FRAMES = 38;
const LAUNCH = 14;
const FLASH = 12;
const BLACK = 36;
const YELLOW = "#ffff00";

// Deterministic RNG: same frames on every machine, no Math.random anywhere.
function mulberry32(seed) {
  return function () {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

async function wordCells(text) {
  const face = new FontFace("Pixelify", "url(/fonts/PixelifySans.ttf)");
  document.fonts.add(await face.load());
  await document.fonts.load("100px Pixelify");

  // draw at video resolution, then box-average down to the character grid so
  // letterforms keep the same weight as the type-in captions
  const src = document.createElement("canvas");
  src.width = W;
  src.height = H;
  const ctx = src.getContext("2d", { willReadFrequently: true });
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "#fff";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";

  let size = 10;
  for (let s = 10; s < 400; s += 2) {
    ctx.font = `${s}px Pixelify`;
    if (ctx.measureText(text).width <= W * 0.80 && s <= H * 0.42) size = s;
  }
  ctx.font = `${size}px Pixelify`;
  ctx.fillText(text, W / 2, H / 2);

  const dst = document.createElement("canvas");
  dst.width = COLS;
  dst.height = ROWS;
  const dctx = dst.getContext("2d", { willReadFrequently: true });
  dctx.imageSmoothingEnabled = true;
  dctx.imageSmoothingQuality = "high";
  dctx.drawImage(src, 0, 0, W, H, 0, 0, COLS, ROWS);

  const px = dctx.getImageData(0, 0, COLS, ROWS).data;
  const cells = [];
  for (let y = 0; y < ROWS; y++) {
    for (let x = 0; x < COLS; x++) {
      const v = px[(y * COLS + x) * 4] / 255;
      if (v < 0.08) continue;
      const level = Math.min(4, 1 + Math.floor(v * 4));
      cells.push({ x, y, level, v });
    }
  }

  const cx = cells.reduce((a, c) => a + c.x, 0) / cells.length;
  const cy = cells.reduce((a, c) => a + c.y, 0) / cells.length;
  const rMax = Math.max(...cells.map((c) => Math.hypot(c.x - cx, c.y - cy)));

  const rand = mulberry32(0x1e6a1);
  for (const c of cells) {
    const dx = c.x - cx;
    const dy = c.y - cy;
    const r = Math.hypot(dx, dy) || 1;
    const speed = (0.5 + 1.6 * rand()) * (0.45 + r / rMax) * 8;
    c.vx = (dx / r) * speed;
    c.vy = (dy / r) * speed - 0.8; // a little upward bias
    c.death = BLACK - 1 - Math.floor(rand() * 10);
    c.white = rand() < 0.12; // stray white pixels in the flash
  }
  return { cells, size };
}

const t = textmode.create({
  width: W,
  height: H,
  fontSize: 12,
  pixelDensity: 1,
  frameRate: 30,
});

// grid only exists once the renderer has initialised
const grid = await new Promise((resolve) => {
  t.setup(async () => {
    // a 12x12 solid tile makes every cell a square pixel; a font cell is 2:1
    const tile = document.createElement("canvas");
    tile.width = 12;
    tile.height = 12;
    const tc = tile.getContext("2d");
    tc.fillStyle = "#fff";
    tc.fillRect(0, 0, 12, 12);
    await t.loadTileset({ source: tile, columns: 1, rows: 1, map: ["#"] });
    t.grid.cols = COLS;
    t.grid.rows = ROWS;
    resolve({
      cols: t.grid.cols,
      rows: t.grid.rows,
      cw: t.grid.cellWidth,
      ch: t.grid.cellHeight,
    });
  });
});
// let the built-in loading overlay finish its fade before we capture frames
await new Promise((r) => setTimeout(r, 900));
t.noLoop();
t.redraw(1);

await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));

const { cells, size } = await wordCells("legal semantics");
console.log(`cells ${cells.length}  font ${size}px  grid ${grid.cols}x${grid.rows} ` +
            `cell ${grid.cw}x${grid.ch}`);

const cxOff = COLS / 2 - 0.5;
const cyOff = ROWS / 2 - 0.5;

function put(cell, x, y, colour) {
  t.push();
  t.translate(Math.round(x) - cxOff, Math.round(y) - cyOff);
  t.char("#");
  t.charColor(colour);
  t.cellColor(colour); // fill the whole cell, not the glyph's em box
  t.point();
  t.pop();
}

const DIM = ["", "#6f6f00", "#a8a800", "#d4d400", "#ffff00"];

function drawWord(jitter = 0, flash = false) {
  for (const c of cells) {
    put(c, c.x + jitter, c.y, flash ? "#ffffff" : DIM[c.level]);
  }
}

function drawExplosion(tf) {
  const k = 0.14;
  const g = 0.06;
  const f = (1 - Math.exp(-k * tf)) / k;
  for (const c of cells) {
    if (tf > c.death - LAUNCH) continue;
    put(c, c.x + c.vx * f, c.y + c.vy * f + 0.5 * g * tf * tf, YELLOW);
  }
}

let frame = 0;
t.draw(() => {
  t.background(0);
  if (frame < FLASH) drawWord();
  else if (frame < LAUNCH) drawWord(frame - FLASH, true);
  else if (frame < BLACK) drawExplosion(frame - FLASH);
});

window.TOTAL_FRAMES = TOTAL_FRAMES;
window.renderFrame = async (i) => {
  frame = i;
  t.redraw(1);
  // let the compositor present the frame before the screenshot
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
};
window.__ready = true;
