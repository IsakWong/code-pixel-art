"use strict";

// 原寸光源框限制采光范围。亮度取自当前色盘的灯管、灯芯和玻璃，避免换色后误点亮墙面。
function neonWorld(engine, art, street, scheme) {
  const { width: w, height: h } = art;
  const pixels = art.getContext("2d").getImageData(0, 0, w, h).data;
  const pink = [255, 22, 103], cyan = [13, 187, 255], amber = [255, 116, 28];
  const red = [255, 54, 18], honey = [255, 171, 64], purple = [244, 13, 236];
  const moon = scheme === "pulse" ? [255, 47, 206] : scheme === "dawn" ? [255, 221, 128] : [93, 194, 255];
  // 每项为左上角、宽高、光色和强度。灯箱和室内光独立调节。
  const signs = street ? [
    [130, 65, 22, 103, pink, 1.45], [260, 19, 23, 112, red, 1.05],
    [193, 103, 13, 28, scheme === "pulse" ? purple : cyan, 1.35],
    [0, 157, 121, 19, cyan, 1.3], [86, 193, 28, 13, pink, 1.55],
    [285, 140, 121, 22, red, 1.08], [419, 100, 34, 40, cyan, .9],
    [424, 105, 23, 22, pink, 1.4], [412, 173, 26, 29, cyan, 1.24],
    [412, 149, 42, 5, cyan, 1.7], [256, 186, 12, 12, red, 2.0],
    [425, 51, 21, 29, pink, .85], [0, 219, 128, 17, cyan, .35],
    [300, 219, 90, 5, red, .95], [410, 219, 39, 5, cyan, 1.5],
    [106, 270, 63, 18, pink, 1.15], [396, 270, 56, 18, cyan, 1.15]
  ] : [
    [238, 26, 33, 96, cyan, .7], [244, 30, 22, 90, pink, 1.35],
    [209, 114, 24, 28, red, 1.0], [119, 244, 46, 44, cyan, .53]
  ];
  if (street && scheme === "pulse") signs.push([150, 85, 110, 141, purple, .58]);
  const windows = street ? [
    [170, 24, 38, 38, moon, .69], [134, 151, 146, 7, honey, .5],
    [16, 187, 60, 30, amber, 1.11], [303, 169, 84, 32, honey, .97],
    [285, 162, 13, 22, red, 1.6], [393, 161, 14, 23, red, 1.6],
    [174, 199, 32, 14, honey, 2.0], [346, 108, 25, 25, amber, 1.15],
    [303, 55, 27, 20, red, .67], [390, 55, 26, 20, red, .67],
    [80, 111, 32, 28, amber, .47], [3, 111, 26, 28, amber, .47],
    [294, 270, 91, 18, amber, 1.55]
  ] : [
    [42, 33, 65, 65, moon, .48], [366, 56, 60, 90, amber, .81],
    [374, 71, 27, 13, honey, 1.13], [310, 67, 14, 22, amber, 1.43],
    [478, 67, 14, 22, amber, 1.43], [336, 230, 100, 58, amber, .75]
  ];

  // 只在切换画面和色盘时生成两张光晕纹理。模糊灯光，底图保持最近邻采样。
  function halo(zones) {
    const sources = surface(w, h).getContext("2d");
    const lights = sources.createImageData(w, h);
    for (const [x, y, width, height, tint, power] of zones) {
      for (let v = y; v < y + height; v++) {
        for (let u = x; u < x + width; u++) {
          const i = 4 * (u + v*w);
          const peak = Math.max(pixels[i], pixels[i+1], pixels[i+2]);
          const intensity = power * Math.max(0, (peak - 96) / 159);
          for (let c = 0; c < 3; c++) lights.data[i+c] += tint[c] * intensity;
          lights.data[i+3] = 255;
        }
      }
    }
    sources.putImageData(lights, 0, 0);
    const glow = surface(w, h).getContext("2d");
    glow.fillStyle = "black";
    glow.fillRect(0, 0, w, h);
    glow.globalCompositeOperation = "lighter";
    for (const [radius, amount] of [[2, .27], [8, .54], [21, .79], [39, .46]]) {
      glow.filter = "blur(" + radius + "px)";
      glow.globalAlpha = amount;
      glow.drawImage(sources.canvas, 0, 0);
    }
    const texture = new THREE.CanvasTexture(glow.canvas);
    texture.generateMipmaps = false;
    texture.minFilter = texture.magFilter = THREE.NearestFilter;
    return texture;
  }

  const uniforms = {
    lamps: { value: halo(signs) }, rooms: { value: halo(windows) },
    signPower: { value: 0 }, roomPower: { value: 0 },
    motion: { value: false }, seconds: { value: 0 }
  };
  function shader(material) {
    material.onBeforeCompile = program => {
      Object.assign(program.uniforms, uniforms);
      program.fragmentShader = `
        varying vec2 vMapUv;
        uniform sampler2D map, lamps, rooms;
        uniform float signPower, roomPower, seconds;
        uniform bool motion;
        void main() {
          vec2 uv = vMapUv;
          vec2 size = vec2(textureSize(map, 0));
          vec2 p = floor(vec2(uv.x, 1.0 - uv.y) * size);
          float wave = 0.0;
          float pulse = 1.0;
          if (motion) {
            pulse += 0.18 * sin(seconds * 1.72 + p.x * 0.012);
            if (p.y >= 270.0) {
              float d = p.y - 270.0;
              wave = sin(d * 1.76 + seconds * 2.1 + p.x * 0.048)
                   + 0.55 * sin(d * 0.94 - seconds * 1.38 + p.x * 0.019);
              uv.x += floor(wave * (0.8 + d * 0.08) + 0.5) / size.x;
            }
          }
          vec3 base = texture2D(map, uv).rgb;
          vec3 light = texture2D(lamps, uv).rgb * signPower * pulse
                     + texture2D(rooms, uv).rgb * roomPower;
          base += wave * 0.12 * max(vec3(0.0), base - 0.09);
          // 压缩高光，让浅色字管与窗框在亮部依然可辨。
          vec3 color = 1.0 - (1.0 - base) * exp(-light);
          gl_FragColor = vec4(color, 1.0);
        }`;
    };
    material.addEventListener("dispose", () => {
      uniforms.lamps.value.dispose();
      uniforms.rooms.value.dispose();
    });
  }

  const draw = engine.prepare(w, h, [{ image: art, x: 0, y: 0, shader }]);
  let frame, last = 0;
  function stop() { cancelAnimationFrame(frame); }
  function animate(now) {
    if (now - last >= 1000 / 24) {
      uniforms.seconds.value += Math.min(now - last, 100) / 1000;
      last = now;
      draw();
    }
    frame = requestAnimationFrame(animate);
  }
  function paintCity(comparing) {
    stop();
    const on = !comparing && $("cityFx").checked;
    const level = !on ? 0 : scheme === "dawn" ? .39 : scheme === "pulse" ? 1.18 : 1;
    uniforms.signPower.value = level * +$("cityGlow").value / 100;
    uniforms.roomPower.value = level * +$("windowLight").value / 100;
    uniforms.motion.value = on && street && $("cityMotion").checked;
    draw();
    if (uniforms.motion.value) {
      last = performance.now();
      frame = requestAnimationFrame(animate);
    }
  }
  return { w, h, items: [], paintCity, stop };
}
