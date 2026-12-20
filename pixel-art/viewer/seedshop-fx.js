"use strict";

// 地面用两条斜轴。图集各件尺寸不同，用实际切片边界替代固定方格。
function seedshopGuides(kit, key, w, h) {
  let lines = "";
  if (key === "atlas") {
    for (const { rect: [x,y,a,b] } of Object.values(kit.frames)) {
      lines += `<rect x="${x}" y="${y}" width="${a}" height="${b}"/>`;
    }
  } else {
    const [ox,oy] = kit.origin, [dx,dy] = kit.tile, [cols,rows] = kit.grid;
    for (const [sign, count, span] of [[1,cols,rows],[-1,rows,cols]]) {
      for (let i=0; i<=count; i++) {
        lines += `<path d="M${ox+sign*i*dx/2} ${oy+i*dy/2}l${-sign*span*dx/2} ${span*dy/2}"/>`;
      }
    }
  }
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" fill="none" stroke="white" stroke-opacity=".55" stroke-width=".5">${lines}</svg>`;
  return 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")';
}

function seedshopWorld(engine, kit, art, single) {
  const { width: w, height: h } = art;
  const [ox,oy] = kit.origin;
  const items = single ? [[single.key, single.x + kit.frames[single.key].anchor_px[0], single.base, 0]] :
    kit.casters.map(([key,u,v,z]) => [key, ox+u-v, oy+Math.floor((u+v)/2)-z, z]);
  const planes = kit.originals.receivers.pixels.data;
  const glass = kit.originals.glass.pixels.data;
  const overlay = surface(w,h);
  const ctx = overlay.getContext("2d");


  // 将窗格反投到当前可见平面。贴图的 0 表示墙面、物件立面或屋外，1 是地面。
  const sun = {
    power: { value: 0 }, ray: { value: [0,0] }, origin: { value: [ox,oy] },
    extent: { value: kit.grid.map(n => n * kit.tile[0] / 2) }
  };
  function shader(material) {
    for (const name of ["receivers", "glass"]) {
      const map = new THREE.CanvasTexture(kit.originals[name].canvas);
      map.generateMipmaps = false;
      map.minFilter = map.magFilter = THREE.NearestFilter;
      sun[name] = { value: map };
      material.addEventListener("dispose", () => map.dispose());
    }
    material.onBeforeCompile = program => {
      Object.assign(program.uniforms, sun);
      program.fragmentShader = `
        varying vec2 vMapUv;
        uniform sampler2D map, receivers, glass;
        uniform float power;
        uniform vec2 ray, origin, extent;
        void main() {
          vec2 size = vec2(textureSize(map, 0));
          vec2 p = floor(vec2(vMapUv.x, 1.0 - vMapUv.y) * size);
          vec3 color = texture2D(map, vMapUv).rgb;
          float z = round(texture2D(receivers, vMapUv).r * 255.0) - 1.0;
          float du = ray.y + 0.5 * ray.x;
          if (power > 0.0 && du > 0.01 && z >= 0.0) {
            float t = (p.y - origin.y + z + (p.x - origin.x) * 0.5) / du;
            vec2 src = (p + 0.5 - t * (ray + vec2(0.,1.))) / size;
            src.y = 1.0 - src.y;
            vec2 px = 1.0 / size;
            float beam = texture2D(glass, src).r * 0.6;
            beam += 0.1 * (texture2D(glass,src+vec2(px.x,0.)).r + texture2D(glass,src-vec2(px.x,0.)).r
                         + texture2D(glass,src+vec2(0.,px.y)).r + texture2D(glass,src-vec2(0.,px.y)).r);
            float light = beam * power * clamp(1.1 - t * 0.005, 0.0, 1.0);
            color = mix(color, vec3(1.0,0.975,0.69), min(0.86,light*0.72));
          }
          // 沿入射方向采样透光区域，保留窗框和垂藤打断的光束。
          if (power > 0.0 && du > 0.01) {
            vec2 stepUv = vec2(ray.x,-ray.y-1.0) / size;
            float haze = 0.0;
            for (int i=0; i<24; i++) {
              float t = float(i)*2.0;
              vec2 at = vec2(du*t, du*t - (p.x-origin.x));
              if (any(lessThan(at,vec2(0.0))) || any(greaterThan(at,extent))) continue;
              if (at.x < p.y-origin.y+0.5*(p.x-origin.x)) continue;
              haze += texture2D(glass,vMapUv-stepUv*t).r * (1.0-t/48.0);
            }
            color = mix(color, vec3(1.0,0.95,0.66), power * haze * 0.031);
          }
          gl_FragColor = vec4(color,1.0);
        }`;
    };
  }
  const layers = [{ image: art, x:0, y:0, shader: single ? undefined : shader }, { image: overlay, x:0, y:0 }];
  if (single) layers.push(single);
  const draw = engine.prepare(w,h,layers,overlay);

  function paintShop(comparing) {
    const angle = +$("azimuth").value * Math.PI / 180;
    const length = +$("length").value / 100;
    const dx = -Math.sin(angle) * length * (single ? .7 : 3.55);
    const dy = Math.cos(angle) * length * (single ? .56 : 2.34);
    const cast = !comparing && $("shadow").checked && length > 0;
    const ambient = !comparing && $("ambient").checked;
    sun.power.value = !single && !comparing && $("sunlight").checked ? +$("sunPower").value / 100 : 0;
    sun.ray.value = [dx,dy];
    const opacity = +$("opacity").value / 100, strength = +$("strength").value / 100;
    const radius = +$("radius").value;
    const effect = ctx.createImageData(w,h);
    const levelAt = i => single ? 0 : planes[4*i]-1;
    const ao = new Uint8ClampedArray(w*h);
    // 直接写入整数像素，避免浏览器在反复读回路径时切换抗锯齿方式。
    function shadow(x,y,z) {
      if (x<0 || y<0 || x>=w || y>=h) return;
      const i = y*w+x;
      if (levelAt(i) === z) effect.data[4*i+3] = 255*opacity;
    }

    // 柜顶和桌上的小物只在各自所在的平面投影。
    for (const [key,x,y,z] of items) {
      const tops = kit.tops[key];
      for (const [a,b,r] of kit.feet[key]) {
        const X = x+a, Y = y+b;
        if (ambient) {
          const reach = r + radius;
          for (let v=Math.max(0,Y-reach);v<=Math.min(h-1,Y+reach);v++) {
            for (let u=Math.max(0,X-reach);u<=Math.min(w-1,X+reach);u++) {
              const i = v*w+u;
              if (levelAt(i) !== z) continue;
              const d = Math.max(0,Math.hypot(u-X, 1.75*(v-Y))-r);
              ao[i] = Math.max(ao[i],255*Math.max(0,1-d/radius)**2);
            }
          }
        }
        if (!cast || !tops) continue;
        const [, , , , height] = tops.find(([u,v,A,B]) => b+a/2 >= u && b+a/2 <= u+A
          && b-a/2 >= v && b-a/2 <= v+B);
        for (let t=0;t<=height;t++) {
          const sx = X+Math.round(dx*t), sy = Y+Math.round(dy*t);
          for (let j=1-r;j<r;j++) {
            for (let i=1-r;i<r;i++) if (Math.abs(i)+Math.abs(j) <= r) shadow(sx+i,sy+j,z);
          }
        }
      }
      if (!cast) continue;
      if (tops) {
        // 桌板是平行于地板的菱形。四条腿各自落地，不把整张桌子当成一堵墙。
        for (const [a,b,A,B,height] of tops) {
          const sx = x+Math.round(dx*height), sy = y+Math.round(dy*height);
          for (let u=a;u<a+A;u++) {
            for (let v=b;v<b+B;v++) shadow(sx+u-v,sy+Math.floor((u+v)/2),z);
          }
        }
      } else {
        // 保留花叶和壶嘴的透明轮廓。沿轴压扁每行，再补足像素间隙。
        const [ax,ay] = kit.frames[key].anchor_px;
        const { data, width } = kit.originals[key].pixels;
        const depth = Math.max(2, Math.ceil(kit.feet[key][0][2]*.58));
        for (let row=0; row<ay; row++) {
          const left = Math.round(x-ax+dx*(ay-row));
          const foot = Math.round(y+dy*(ay-row));
          for (let col=0; col<width; col++) {
            if (!data[(row*width+col)*4+3]) continue;
            for (let j=0; j<depth; j++) shadow(left+col,foot+j-Math.floor(depth/2),z);
          }
        }
      }
    }

    const du = dy + dx/2;
    for (let i=0;i<w*h;i++) {
      const j = i*4;
      const dark = 1 - (1-effect.data[j+3]/255)*(1-ao[i]*strength/255);
      // 无 WebGL 2 时仍用相同的窗格、方向和落点，省略光斑边缘的额外采样。
      let lit = 0;
      if (!engine.shaders && sun.power.value && du > .01 && levelAt(i) >= 0) {
        const x = i%w, y = Math.floor(i/w);
        const t = (y-oy+levelAt(i)+(x-ox)/2)/du;
        const u = Math.round(x-t*dx), v = Math.round(y-t*(dy+1));
        if (u>=0 && u<w && v>=0 && v<h && glass[(u+w*v)*4]) {
          lit = Math.min(.86,sun.power.value*.72*Math.min(1,1.1-t*.005))*(1-dark);
        }
      }
      if (!dark && !lit) continue;
      const alpha = dark+lit;
      effect.data[j] = (41*dark + 255*lit)/alpha;
      effect.data[j+1] = (18*dark + 249*lit)/alpha;
      effect.data[j+2] = (63*dark + 176*lit)/alpha;
      effect.data[j+3] = 255*alpha;
    }
    ctx.putImageData(effect,0,0);
    draw();
  }
  return { w, h, items, paintShop };
}
