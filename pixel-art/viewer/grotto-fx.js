"use strict";

// 只在原寸计算。上层水面是独立的透明平面，遮罩以外始终露出下层的场景。
function grottoWorld(engine, kit, key, get) {
  const scene = key === "scene";
  const art = get(key);
  const w = scene ? art.width : Math.max(72, art.width + 48);
  const waterY = scene ? kit.waterY : art.height + 16;
  const h = scene ? art.height : waterY + Math.ceil(art.height / 2) + 8;
  const base = surface(w, h), pool = surface(w, h - waterY);
  const ctx = base.getContext("2d", { willReadFrequently: true });
  const water = pool.getContext("2d");
  const dx = Math.floor((w - art.width) / 2), dy = scene ? 0 : 16;
  if (!scene) {
    ctx.fillStyle = "#061e28";
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = "#04141c";
    ctx.fillRect(0, waterY, w, h - waterY);
  }
  ctx.drawImage(art, dx, dy);
  const raw = ctx.getImageData(0, 0, w, h);
  const lit = ctx.createImageData(w, h);
  const reflection = water.createImageData(w, h - waterY);
  const mask = scene && kit.originals.mask.pixels.data;
  const draw = engine.prepare(w, h, [{ image: base, x: 0, y: 0 }, { image: pool, x: 0, y: waterY }], pool);

  // 母盘决定哪些像素会发光，试色后的亮部决定光的颜色。
  const emitters = [];
  const pixels = kit.originals[key].pixels.data;
  const colors = new Map();
  for (const [type, values] of Object.entries(kit.sources)) {
    for (const hex of values) colors.set(parseInt(hex.slice(1), 16), type);
  }
  for (let i = 0; i < pixels.length; i += 4) {
    if (!pixels[i+3]) continue;
    const type = colors.get((pixels[i] << 16) | (pixels[i+1] << 8) | pixels[i+2]);
    if (!type) continue;
    const x = dx + i/4 % art.width, y = dy + Math.floor(i/4 / art.width);
    const p = 4 * (y*w+x);
    const tint = type === "algae" ? [0.16, 0.92, 1] : [1.3, 0.64, 0.23];
    emitters.push({ x, y, light: tint.map((factor, c) => raw.data[p+c] * factor) });
  }

  function illuminate(amount, radius) {
    lit.data.set(raw.data);
    if (amount && emitters.length) {
      const sum = new Float32Array(w*h*3);
      const rr = radius*radius;
      for (const { x, y, light } of emitters) {
        for (let v = Math.max(0, y-radius); v <= Math.min(h-1, y+radius); v++) {
          for (let u = Math.max(0, x-radius); u <= Math.min(w-1, x+radius); u++) {
            const d = ((x-u)**2 + (y-v)**2)/rr;
            if (d >= 1) continue;
            const weight = (1-d)**2 / (1 + 50*d);
            const j = (v*w+u)*3;
            for (let c = 0; c < 3; c++) sum[j+c] += light[c] * weight;
          }
        }
      }
      for (let i = 0; i < w*h; i++) {
        for (let c = 0; c < 3; c++) {
          const light = sum[i*3+c];
          // 压住灯芯附近的亮度，保留伞褶与铜壳的像素结构。
          lit.data[i*4+c] += amount * 140 * light / (1400 + light);
        }
      }
    }
    ctx.putImageData(lit, 0, 0);
  }

  let timer = 0, phase = 0;
  function stop() { clearTimeout(timer); }

  function paintPool(comparing) {
    stop();
    const glow = !comparing && $("glow").checked ? +$("bloom").value / 100 : 0;
    const strength = !comparing && $("reflection").checked ? +$("mirror").value / 100 : 0;
    const amplitude = +$("ripple").value;
    illuminate(glow, +$("spread").value);
    if (!strength) {
      water.clearRect(0, 0, w, pool.height);
      draw(true);
      return;
    }

    function wave(refresh) {
      for (let v = 0; v < pool.height; v++) {
        const depth = v / pool.height;
        const rip = Math.sin(v*1.73 + phase) * .64 + Math.sin(v*.63 - phase*.8) * .36;
        // 水线附近固定接触点。远离水线后增大扰动，始终只采样水面上方。
        const shift = Math.round(amplitude * rip * Math.sqrt(depth) * 1.45);
        const row = Math.max(0, waterY-1 - Math.round(v*1.78 + shift*.5));
        for (let x = 0; x < w; x++) {
          const i = (v*w + x)*4;
          if (mask && !mask[waterY*w*4 + i]) continue;
          const sx = Math.min(w-1, Math.max(0, x+shift));
          const j = (row*w + sx)*4;
          const glint = amplitude ? Math.sin(x*.15 + v*2.4 + phase) : 0;
          const alpha = strength * (1 - .55*depth) * (.88 + .12*glint);
          reflection.data[i] = lit.data[j] * .78;
          reflection.data[i+1] = lit.data[j+1] * .95;
          reflection.data[i+2] = lit.data[j+2];
          reflection.data[i+3] = 255 * alpha;
        }
      }
      water.putImageData(reflection, 0, 0);
      draw(refresh);
      if (amplitude && $("flow").checked) {
        timer = setTimeout(() => { phase += .17; wave(false); }, 80);
      }
    }
    wave(true);
  }
  return { w, h, items: [], paintPool, stop, emissive: emitters.length > 0 };
}
