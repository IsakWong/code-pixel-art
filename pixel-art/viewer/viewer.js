"use strict";

const $ = id => document.getElementById(id);
const forestNames = {
  scene: "林溪小屋", cottage: "红瓦小屋", oak: "橡树", pine: "松树", hazel: "榛树",
  bridge: "木桥", fence: "栅栏", sign: "路牌", stump: "树桩", boulder: "苔石",
  shrub: "灌木", mushrooms: "蘑菇", flowers: "小花", poppies: "虞美人", rush: "香蒲",
  lily: "睡莲", grass: "草簇", pebbles: "碎石", wave: "波光", meadow: "草地", trail: "小路", stream: "河岸"
};
const groups = { classic: "经典", world: "场景与物件", limited: "限色练习", paleto: "Paleto 主题", hardware: "复古硬件" };
const flat = new Set(["meadow", "trail", "stream", "lily", "wave"]);
const forest = {
  ...WOODLAND, names: forestNames, originals: {}, base: "day", first: "cottage",
  presets: { day: "林溪 · 白昼", night: "林溪 · 月夜", maple: "林溪 · 枫叶" }
};
function atlasKit(data, base, presets) {
  const names = Object.fromEntries(Object.entries({ ...data.views, ...data.frames })
    .map(([key, entry]) => [key, entry.label]));
  return { ...data, originals: {}, base, first: "cat", presets, names };
}
const port = atlasKit(WHALEPORT, "coral", {
  coral: "01 · 珊瑚夕照", lagoon: "02 · 晴昼碧海", sakura: "03 · 樱粉薄雾", neon: "04 · 霓虹夜航",
  arcade: "05 · PICO-8 街机", woodcut: "06 · 朱墨版画", amber: "07 · 琥珀暮色", pocket: "08 · 四色掌机"
});
const city = atlasKit(NEONROOF, "moon", {
  moon: "01 · 蓝月深夜", pulse: "02 · 紫红霓虹", dawn: "03 · 杏色清晨"
});
const shop = atlasKit(SEEDSHOP, "pear36", { pear36: "屋顶种子铺 · Pear36" });
shop.first = "cloche";
const grotto = {
  ...GROTTO, originals: {}, base: "grotto", first: "veil",
  presets: { grotto: "蓝藻 · Underwater Ruins" }
};
// 原盘可以共享，林溪的 55 色位映射只用于林溪。
for (const [key, { name, group, colors }] of Object.entries(forest.palettes)) {
  if (group) port.palettes[key] = { name, group, colors };
  if (group) city.palettes[key] = { name, group, colors };
  if (group && key !== "underwater-ruins") grotto.palettes[key] = { name, group, colors };
  if (group && key !== shop.base) shop.palettes[key] = { name, group, colors };
}
if (port.palettes["pico-8"]) port.palettes["pico-8"].slots = port.palettes.arcade.slots;
let kit, lastSprite;
let selected = "scene", zoom = 0, comparing = false;
let world, engine, pending, timer;

function notice(text) {
  $("toast").textContent = text;
  $("toast").hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => $("toast").hidden = true, 2200);
}

function surface(w, h) {
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  return canvas;
}

async function decode(url) {
  const img = new Image();
  img.src = url;
  await img.decode();
  if (Math.max(img.width, img.height) > 2048) throw Error("请使用边长不超过 2048 像素的 PNG");
  const canvas = surface(img.width, img.height);
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(img, 0, 0);
  return { canvas, pixels: ctx.getImageData(0, 0, img.width, img.height) };
}

// 所有精灵用同一正交相机。只在原寸绘制，放大由像素化显示完成。
function renderer() {
  const canvas = $("canvas");
  const gl = canvas.getContext("webgl2", { alpha: true, antialias: false, preserveDrawingBuffer: true });
  if (!gl || !window.THREE) {
    if (gl) throw Error("Three.js 文件缺失，请保留 vendor/three 目录");
    $("engine").textContent = "Canvas 2D";
    const ctx = canvas.getContext("2d");
    return { prepare(w, h, list) {
      canvas.width = w;
      canvas.height = h;
      return () => {
        ctx.clearRect(0, 0, w, h);
        for (const { image, x, y } of list) ctx.drawImage(image, x, y);
      };
    } };
  }
  const gpu = new THREE.WebGLRenderer({ canvas, context: gl, alpha: true, preserveDrawingBuffer: true });
  const scene = new THREE.Scene();
  const plane = new THREE.PlaneGeometry(1, 1);
  const materials = new Map();
  $("engine").textContent = "Three.js";
  return { shaders: true, prepare(w, h, list, light) {
    gpu.setSize(w, h, false);
    for (const m of materials.values()) {
      m.map.dispose();
      m.dispose();
    }
    materials.clear();
    scene.clear();
    const camera = new THREE.OrthographicCamera(0, w, h, 0, 0.1, 10);
    camera.position.z = 1;
    list.forEach(({ image, x, y, shader }, i) => {
      if (!materials.has(image)) {
        const map = new THREE.CanvasTexture(image);
        if (!shader) map.colorSpace = THREE.SRGBColorSpace;
        map.magFilter = map.minFilter = THREE.NearestFilter;
        map.generateMipmaps = false;
        const material = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, depthTest: false });
        if (shader) shader(material);
        materials.set(image, material);
      }
      const mesh = new THREE.Mesh(plane, materials.get(image));
      mesh.position.set(x + image.width / 2, h - y - image.height / 2, 0);
      mesh.scale.set(image.width, image.height, 1);
      mesh.renderOrder = i;
      scene.add(mesh);
    });
    return (refreshBase = false) => {
      if (refreshBase) materials.get(list[0].image).map.needsUpdate = true;
      if (light) materials.get(light).map.needsUpdate = true;
      gpu.render(scene, camera);
    };
  } };
}

function rgb(color) {
  const n = parseInt(color.slice(1), 16);
  return [n >> 16, (n >> 8) & 255, n & 255];
}

// 仅本地预览使用近色量化。正式出稿始终按 GPL 色位或材质引用解析。
function recolor(key, theme) {
  const { originals, palettes, presets } = kit;
  if (theme === kit.base || (theme === "maple" && !kit.sprites?.[key]?.maple)) return originals[key].canvas;
  const { width, height, data } = originals[key].pixels;
  const dest = surface(width, height);
  const ctx = dest.getContext("2d");
  const pixels = new ImageData(new Uint8ClampedArray(data), width, height);
  const target = palettes[theme];
  const slots = key !== "custom" && (target.slots || (presets[theme] && target.colors));
  const mapped = new Map();
  if (slots) palettes[kit.base].colors.forEach((c, n) => mapped.set(parseInt(c.slice(1), 16), rgb(slots[n])));
  const colors = target.colors.map(rgb);
  for (let i = 0; i < data.length; i += 4) {
    if (!data[i + 3]) continue;
    const id = (data[i] << 16) | (data[i+1] << 8) | data[i+2];
    if (!mapped.has(id)) {
      let score = Infinity, best;
      for (const c of colors) {
        const d = 3 * (c[0]-data[i])**2 + 4 * (c[1]-data[i+1])**2 + 2 * (c[2]-data[i+2])**2;
        if (d < score) { score = d; best = c; }
      }
      mapped.set(id, best);
    }
    pixels.data.set(mapped.get(id), i);
  }
  ctx.putImageData(pixels, 0, 0);
  return dest;
}

function makeWorld() {
  const scheme = $("scheme").value;
  const cache = {};
  const get = name => cache[name] ??= recolor(name, scheme);
  if (kit === shop && selected === "scene") return seedshopWorld(engine, kit, get("scene"));
  if (kit === city && engine.shaders && (selected === "scene" || selected === "study-1")) {
    return neonWorld(engine, get(selected), selected === "scene", scheme);
  }
  if (kit === grotto && selected !== "custom" && (selected === "scene" || $("backdrop").value === "grass")) {
    return grottoWorld(engine, kit, selected, get);
  }
  let floor, items;
  if (kit.views?.[selected]) {
    floor = get(selected);
    items = [];
  } else if (selected === "scene") {
    const { layout, sprites } = kit;
    floor = get("ground");
    items = Object.entries(layout).flatMap(([key, positions]) => positions.map(([x, y]) => {
      const [ax, ay] = sprites[key].anchor;
      return { key, x: x-ax, y: y-ay, base: y, image: get(key) };
    })).sort((a, b) => a.base - b.base);
  } else {
    const image = get(selected);
    const pad = Math.min(256, Math.ceil(image.height * 0.84)) + 10;
    const w = Math.max(80, image.width + pad * 2);
    const h = Math.max(56, image.height + pad + 14);
    floor = surface(w, h);
    const ctx = floor.getContext("2d");
    if ($("backdrop").value !== "grid") {
      ctx.fillStyle = $("backdrop").value !== "grass" ? "#787e82" : kit === grotto ? "#061e28" :
        ctx.createPattern(get(kit.frames ? "ground" : "meadow"), "repeat");
      ctx.fillRect(0, 0, w, h);
    }
    const x = Math.floor((w-image.width)/2), y = Math.max(10, Math.floor((h-image.height)*.3));
    const anchor = kit.frames?.[selected]?.anchor_px ?? kit.sprites?.[selected]?.anchor;
    const base = y + (anchor?.[1] ?? kit.originals.custom.base);
    items = [{ key: selected, x, y, base, image }];
  }
  const { width: w, height: h } = floor;
  if (kit === shop && kit.feet[selected]) return seedshopWorld(engine, kit, floor, items[0]);
  const light = surface(w, h);
  const layers = [floor, light].map(image => ({ image, x: 0, y: 0 })).concat(items);
  const draw = engine.prepare(w, h, layers, light);
  return { w, h, light, draw, items: items.filter(t => !flat.has(t.key) && (kit !== shop || t.key === "custom")) };
}

// 方向投影将锚点以上的可见像素按高度压到地面。接触遮蔽只使用底部轮廓。
// 同类掩码取最大值，避免林间相邻树冠的投影被重复乘暗。
function paintLight() {
  pending = 0;
  if (world.paintShop) {
    world.paintShop(comparing);
    return;
  }
  if (world.paintCity) {
    world.paintCity(comparing);
    return;
  }
  if (world.paintPool) {
    world.paintPool(comparing);
    return;
  }
  const { w, h, items, light, draw } = world;
  const ctx = light.getContext("2d");
  const cast = !comparing && $("shadow").checked;
  const ambient = !comparing && $("ambient").checked;
  if (!items.length || (!cast && !ambient)) {
    ctx.clearRect(0, 0, w, h);
    draw();
    return;
  }
  const angle = +$("azimuth").value * Math.PI / 180;
  const length = +$("length").value * .007;
  const maxRadius = +$("radius").value;
  const opacity = +$("opacity").value / 100;
  const strength = +$("strength").value / 100;
  const shade = new Uint8Array(w*h), ao = new Uint8Array(w*h);
  for (const { key, x, y, base } of items) {
    const { data, width: sw, height: sh } = kit.originals[key].pixels;
    const scale = Math.min(length, 256 / sh);
    // 小花和碎石的遮蔽范围随自身尺寸缩小，避免暗影盖过主体。
    const radius = Math.max(1, Math.round(maxRadius * Math.min(1, sh/35)));
    for (let u = 0; u < sw; u++) {
      const X = x + u;
      let foot = -1;
      for (let v = sh - 1; v >= 0; v--) {
        const a = data[(v * sw + u)*4+3];
        if (!a) continue;
        if (foot < 0) foot = v;
        if (!cast || !length) continue;
        const height = Math.max(0, base - y - v);
        const sx = X - Math.round(Math.sin(angle)*scale*height);
        const sy = base + Math.round(Math.cos(angle)*scale*height);
        if (sx < 0 || sx >= w) continue;
        // 低角度的薄片仍然有一小段落地厚度。
        const depth = Math.min(3, Math.floor(sh / 24));
        for (let yy = Math.max(0, sy-depth); yy <= Math.min(h-1, sy+depth); yy++) {
          const i = yy*w+sx;
          shade[i] = Math.max(shade[i], a);
        }
      }
      if (!ambient || foot < 0 || y + foot < base - Math.max(2, sh * .09)) continue;
      const Y = y + foot;
      for (let yy = Math.max(Y-radius, 0); yy <= Math.min(Y+radius, h-1); yy++) {
        for (let xx = Math.max(X-radius, 0); xx <= Math.min(X+radius, w-1); xx++) {
          const d = ((xx-X)**2 + 1.7*(yy-Y)**2) / radius**2;
          if (d >= 1) continue;
          const i = yy*w+xx;
          ao[i] = Math.max(ao[i], 255*(1-d)**2);
        }
      }
    }
  }
  const layer = ctx.createImageData(w,h);
  for (let i = 0; i < shade.length; i++) {
    const j = i * 4;
    layer.data[j] = 16;
    layer.data[j+1] = 19;
    layer.data[j+2] = 43;
    layer.data[j+3] = 255 - (255 - shade[i]*opacity) * (1 - ao[i]*strength/255);
  }
  ctx.putImageData(layer, 0, 0);
  draw();
}

function updateLight() {
  for (const slider of document.querySelectorAll('input[type="range"]')) {
    slider.previousElementSibling.querySelector("output").value = slider.value + slider.dataset.unit;
    slider.style.setProperty("--pct", (slider.value-slider.min)*100/(slider.max-slider.min) + "%");
  }
  $("arrow").style.transform = "rotate(" + $("azimuth").value + "deg)";
  const sun = !$("sunPanel").hidden && $("sunlight").checked;
  $("sunSettings").disabled = !sun;
  $("lighting").disabled = !sun && ($("shadow").disabled || !$("shadow").checked);
  $("opacity").disabled = !$("shadow").checked;
  $("occlusion").disabled = $("ambient").disabled || !$("ambient").checked;
  $("glowSettings").disabled = $("glow").disabled || !$("glow").checked;
  $("citySettings").disabled = $("cityFx").disabled || !$("cityFx").checked;
  $("reflectionSettings").disabled = !$("reflection").checked;
  if (!pending) pending = requestAnimationFrame(paintLight);
}

function fit() {
  if (!world) return;
  const { w, h } = world;
  const stage = $("stage");
  const ideal = Math.min((stage.clientWidth-20)/w, (stage.clientHeight-20)/h);
  const factor = zoom || (ideal >= 1 && Math.floor(ideal) >= ideal*.92 ? Math.floor(ideal) : ideal);
  $("art").style.width = Math.round(w*factor) + "px";
  $("art").style.height = Math.round(h*factor) + "px";
  $("zoom").textContent = Math.round(factor * 100) + "%";
  const step = selected === "atlas" ? kit.cell || 8 :
    selected === "scene" || kit.views?.[selected] ? kit.tile[0] : (factor >= 6 ? 1 : 8);
  $("guides").style.backgroundSize = (100*step/w) + "% " + (100*step/h) + "%";
  $("guides").style.backgroundImage = "";
  if (kit === shop && kit.views[selected]) {
    $("guides").style.backgroundSize = "100% 100%";
    $("guides").style.backgroundImage = seedshopGuides(shop, selected, w, h);
  }
  $("less").disabled = factor <= .25;
  $("more").disabled = factor >= 24;
}

function nudge(sign) {
  let factor = $("art").offsetWidth/world.w;
  zoom = Math.max(.25, Math.min(24, sign > 0 ? Math.floor(factor+.01)+1 : Math.ceil(factor-.01)-1));
  fit();
  $("stage").scrollLeft = ($("stage").scrollWidth - $("stage").clientWidth)/2;
  $("stage").scrollTop = ($("stage").scrollHeight - $("stage").clientHeight)/2;
}

function swatches() {
  const theme = $("scheme").value;
  const set = kit.palettes[theme];
  const local = selected === "custom";
  const colors = local && theme === kit.base ? kit.originals.custom.colors : set.colors;
  $("method").textContent = theme === kit.base ? "原始配色" : local ? "近似换色" :
    theme === "maple" ? "叶片材质替换" : (theme === "night" || set.slots) ?
      kit.palettes[kit.base].colors.length + " 色位映射" : "近似换色";
  $("number").textContent = (colors.length > 256 ? "前 256" : colors.length) + " 色";
  $("swatches").style.setProperty("--cols", colors.length > 66 ? 16 : Math.min(11, colors.length));
  $("swatches").replaceChildren(...colors.slice(0, 256).map(color => {
    const button = document.createElement("button");
    button.style.background = color;
    button.title = color;
    button.setAttribute("aria-label", "复制 " + color);
    button.onpointerenter = () => $("hex").textContent = color;
    button.onpointerleave = () => $("hex").textContent = "点击复制色值";
    button.onclick = async () => {
      try { await navigator.clipboard.writeText(color); notice("已复制 " + color); }
      catch { window.prompt("复制色值", color); }
    };
    return button;
  }));
}

function activate(key) {
  const changed = key !== selected;
  if (changed) zoom = 0;
  selected = key;
  const single = key !== "scene" && !kit.views?.[key];
  if (single) lastSprite = key;
  const prompt = key === "scene" ? kit.prompt : kit.views?.[key]?.prompt;
  $("brief").hidden = !prompt;
  $("prompt").textContent = prompt || "";
  $("cityPanel").hidden = kit !== city || !prompt;
  $("cityFx").disabled = !engine.shaders;
  $("noShader").hidden = !!engine.shaders;
  $("cityMotion").closest("label").hidden = key !== "scene";
  $("backdrop").hidden = !single;
  if (kit === grotto) $("backdrop").options[0].textContent = key === "custom" ? "暗底" : "浅潭";
  $("art").classList.toggle("transparent", key === "atlas" || (single && $("backdrop").value === "grid"));
  $("scene").setAttribute("aria-pressed", !single && key !== "atlas");
  $("atlas").setAttribute("aria-pressed", key === "atlas");
  $("sprite").setAttribute("aria-pressed", single);
  $("scheme").options[0].textContent = key === "custom" ? "导入原色" : kit.presets[kit.base];
  if (kit === forest) {
    $("scheme").querySelector('[value="maple"]').disabled = key === "custom";
    if (key === "custom" && $("scheme").value === "maple") $("scheme").value = kit.base;
  }
  for (const button of $("assets").children) {
    const active = button.dataset.key === key;
    button.setAttribute("aria-pressed", active);
    if (active && changed) {
      const shelf = $("assets");
      const offset = button.getBoundingClientRect().left - shelf.getBoundingClientRect().left;
      if (offset < 0 || offset + button.offsetWidth > shelf.clientWidth) {
        shelf.scrollLeft += offset - (shelf.clientWidth - button.offsetWidth) / 2;
      }
    }
  }
  world?.stop?.();
  world = makeWorld();
  $("sunPanel").hidden = kit !== shop || key !== "scene";
  const pool = !!world.paintPool;
  $("glowPanel").hidden = $("reflectionPanel").hidden = !pool;
  $("shadow").closest("section").hidden = $("ambient").closest("section").hidden = pool;
  $("glow").disabled = pool && !world.emissive;
  $("glow").title = $("glow").disabled ? "本件没有发光色位" : "";
  const planar = !world.items.length;
  for (const id of ["shadow", "ambient", "compare"]) {
    $(id).disabled = planar && !((pool || world.paintCity) && id === "compare");
    $(id).title = $(id).disabled ? "平面素材不生成落地阴影" : (id === "compare" ? "按住按钮或空格键对比光影" : "");
  }
  $("title").textContent = kit.names[key];
  const info = single ? kit.originals[key].canvas : $("canvas");
  $("size").textContent = info.width + " × " + info.height + " px" + (key === "custom" ? "" : " · " + kit.ppu + " PPU");
  fit();
  swatches();
  updateLight();
}

function library() {
  $("assets").replaceChildren(...Object.entries(kit.names).map(([key, name]) => {
    const el = document.createElement("button");
    el.dataset.key = key;
    const label = document.createElement("span");
    label.textContent = name;
    const img = new Image();
    img.alt = "";
    img.src = key === "scene" && kit === forest ? "../examples/woodland/preview/scene.png" : kit.originals[key].canvas.toDataURL();
    el.append(img, label);
    el.onclick = () => activate(key);
    return el;
  }));
  scrollButtons();
}

function scrollButtons() {
  const s = $("assets");
  $("prev").disabled = s.scrollLeft <= 1;
  $("next").disabled = s.scrollLeft + s.clientWidth >= s.scrollWidth-1;
  $("count").textContent = s.childElementCount;
}

async function openFile(file) {
  if (!file) return;
  if (file.type !== "image/png") return notice("请选择 PNG 精灵");
  const url = URL.createObjectURL(file);
  try {
    const art = await decode(url);
    let i = art.pixels.data.length - 1;
    while (i >= 0 && !art.pixels.data[i]) i -= 4;
    if (i < 0) throw Error("PNG 完全透明");
    art.base = Math.floor(i/4/art.canvas.width);
    const colors = new Set();
    const pixels = art.pixels.data;
    for (let j = 0; j < pixels.length && colors.size <= 256; j += 4) {
      if (pixels[j+3]) colors.add((pixels[j]<<16) | (pixels[j+1]<<8) | pixels[j+2]);
    }
    art.colors = Array.from(colors, n => "#" + n.toString(16).padStart(6, "0").toUpperCase());
    kit.originals.custom = art;
    kit.names.custom = file.name;
    $("scheme").value = kit.base;
    zoom = 0;
    library();
    $("assets").scrollLeft = $("assets").scrollWidth;
    activate("custom");
  } catch (error) { notice(error.message); }
  finally { URL.revokeObjectURL(url); }
}

function changeExample() {
  kit = { woodland: forest, whaleport: port, grotto, neonroof: city, seedshop: shop }[$("example").value];
  lastSprite = kit.first;
  zoom = 0;
  $("atlas").hidden = !kit.frames;
  $("backdrop").value = "grass";
  $("backdrop").options[0].textContent = kit === grotto ? "浅潭" : kit === city ? "砖墙" : kit === port ? "沙地" : "草地";
  if (kit === shop) $("backdrop").options[0].textContent = "杉木板";
  $("scheme").replaceChildren();
  for (const [id, name] of Object.entries(kit.presets)) $("scheme").add(new Option(name, id));
  for (const [id, name] of Object.entries(groups)) {
    const group = document.createElement("optgroup");
    group.label = name;
    for (const [key, p] of Object.entries(kit.palettes)) {
      if (p.group === id) group.append(new Option(p.name + (p.slots ? " · 映射" : ""), key));
    }
    $("scheme").append(group);
  }
  $("assets").scrollLeft = 0;
  library();
  activate("scene");
}

function bind() {
  $("example").onchange = changeExample;
  $("scheme").onchange = $("backdrop").onchange = () => activate(selected);
  $("scene").onclick = () => activate("scene");
  $("atlas").onclick = () => activate("atlas");
  $("sprite").onclick = () => activate(lastSprite);
  $("open").onclick = () => $("file").click();
  $("file").onchange = e => { openFile(e.target.files[0]); e.target.value = ""; };
  window.ondragover = e => { e.preventDefault(); $("drop").hidden = false; };
  window.ondragleave = e => { if (!e.relatedTarget) $("drop").hidden = true; };
  window.ondrop = e => { e.preventDefault(); $("drop").hidden = true; openFile(e.dataTransfer.files[0]); };
  $("save").onclick = () => {
    if (pending) { cancelAnimationFrame(pending); paintLight(); }
    const link = document.createElement("a");
    link.download = selected + "-" + $("scheme").value + ".png";
    link.href = $("canvas").toDataURL("image/png");
    link.click();
  };
  $("fullscreen").onclick = () => document.fullscreenElement ? document.exitFullscreen() : $("editor").requestFullscreen();
  $("showGrid").onclick = () => {
    $("guides").hidden = !$("guides").hidden;
    $("showGrid").setAttribute("aria-pressed", !$("guides").hidden);
  };
  $("less").onclick = () => nudge(-1);
  $("more").onclick = () => nudge(1);
  $("zoom").onclick = () => { zoom = 0; fit(); };
  $("prev").onclick = () => $("assets").scrollBy({ left: -$("assets").clientWidth*.8, behavior: "smooth" });
  $("next").onclick = () => $("assets").scrollBy({ left: $("assets").clientWidth*.8, behavior: "smooth" });
  $("assets").onscroll = scrollButtons;
  for (const input of document.querySelectorAll("aside input")) input.oninput = updateLight;
  $("reset").onclick = () => {
    for (const el of document.querySelectorAll("aside input")) {
      if (el.type === "range") el.value = el.defaultValue;
      else el.checked = el.defaultChecked;
    }
    $("scheme").value = kit.base;
    $("backdrop").value = "grass";
    zoom = 0;
    activate(selected);
  };
  function compare(value) {
    if (comparing === value) return;
    comparing = value;
    $("compare").setAttribute("aria-pressed", value);
    updateLight();
  }
  $("compare").onpointerdown = e => { e.currentTarget.setPointerCapture(e.pointerId); compare(true); };
  $("compare").onlostpointercapture = () => compare(false);
  window.onblur = () => compare(false);
  window.onkeydown = e => {
    if (e.code === "Space" && !$("compare").disabled && !["INPUT","SELECT"].includes(e.target.tagName)) {
      e.preventDefault();
      compare(true);
    }
  };
  window.onkeyup = e => { if (e.code === "Space") compare(false); };
  new ResizeObserver(() => { fit(); scrollButtons(); }).observe($("stage"));
}

async function start() {
  async function load(example, assets) {
    await Promise.all(Object.entries(assets).map(async ([key, asset]) => {
      example.originals[key] = await decode(asset.src);
    }));
  }
  await Promise.all([
    load(forest, { ...forest.sprites, ground: { src: forest.ground } }),
    ...[port, city, shop].map(example => load(example, { ...example.views, ground: { src: example.ground } })),
    load(shop, { receivers: { src: shop.receivers }, glass: { src: shop.windowMask } }),
    load(grotto, { ...grotto.views, ...grotto.sprites, mask: { src: grotto.water } })
  ]);
  // 单件预览直接从透明图集按切片表读取，保留整格和原锚点。
  for (const example of [port, city, shop]) {
    for (const [key, { rect: [x, y, w, h] }] of Object.entries(example.frames)) {
      const canvas = surface(w, h);
      const ctx = canvas.getContext("2d");
      ctx.drawImage(example.originals.atlas.canvas, x, y, w, h, 0, 0, w, h);
      example.originals[key] = { canvas, pixels: ctx.getImageData(0, 0, w, h) };
    }
  }
  engine = renderer();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    $("flow").defaultChecked = $("cityMotion").defaultChecked = false;
  }
  bind();
  const example = $("example");
  example.value = location.hash.slice(1);
  if (example.selectedIndex < 0) example.selectedIndex = 0;
  changeExample();
}

start().catch(error => { notice("预览加载失败，" + error.message); console.error(error); });
