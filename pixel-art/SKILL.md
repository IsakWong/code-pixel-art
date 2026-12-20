---
name: pixel-art
description: Create, edit, recolor, and review pixel art for games. Use for PixelSpec tiles, props, scenes, sprites, icons, frame animations, layered Aseprite files, palette or material swaps, multi-theme projects, and Three.js shadow previews. Check assets against project PPU, reference art, materials, and backgrounds at native size.
---

# code-pixel-art

**English** · [简体中文](SKILL.zh-CN.md)

For requests in Chinese, follow the [Chinese instructions](SKILL.zh-CN.md) and their linked Chinese references. Respond in the user's preferred language.

Establish whether the user wants a review, a candidate, a source edit, or engine integration. For a read-only review, provide evidence and recommendations only. Before revising existing art, open the active source and a reference at the same scale. Check canvas size, visible bounds, anchors, layers, tags, and frame durations. Give hand-edited pixels precedence over outdated generation parameters.

## Install and run

Copy the entire `pixel-art/` directory into the agent’s skills folder. Keep `vendor/` and the bundled [license](vendor/codeart2d/LICENSE). Use Python 3.10 or later. Run commands from the project root, replacing `<skill-dir>` with the folder containing this file and `<tool>` with the path to [scripts/pixel_art.py](scripts/pixel_art.py). Use the same interpreter to install [dependencies](requirements.txt) and draw the assets.

```sh
python -m pip install -r "<skill-dir>/requirements.txt"
python "<tool>" --help
python "<tool>" check --project Art
```

Initializing a project and checking its configuration use the Python standard library. Drawing uses the bundled [codeart2d core](vendor/codeart2d/ORIGIN), NumPy, and Pillow. It runs without an additional skill, image service, Aseprite installation, or game engine.

## Choose a workflow

1. **Set up a project or theme.** Use [Projects and materials](references/project.md) to establish PPU, tile dimensions, perspective, lighting, outlines, shading rules, and palettes. Reuse settings supported by project specifications and approved art. Run `init` only for a new project. Use `check` or `add-theme` for an existing one.
2. **Draw or redraw.** Read [Drawing and review](references/art.md), then follow the [PixelSpec workflow](references/workflow.md). Resolve materials for the requested themes and run `draw` to produce layered files and individual frames. Keep the inputs in the project. Select themes per asset. Keep local art requests scoped to that asset.
3. **Edit an existing source.** Change only the requested frames and layers. Write to a new file with `edit`. Preserve the original and verify untouched frames, anchors, and animation tags. Deliver a candidate unless the user has requested replacement.
4. **Review and deliver.** Run `verify` to check colors and transparency on every frame. Use `preview` to compare with the original and neighboring assets on the target background at 1× and nearest-neighbor enlargement. Check extremes, timing, and loops in motion. Report themes, procedural inputs, changes, and checks. Distinguish source validation, engine import, and in-game observations.

## Choose colors and preview lighting

Consult the [50 palettes and their sources](palettes/README.md). For a new project, import a master palette with `init --master <file.gpl>` and configure its materials. A palette prepared for swapping must match the source slot meanings as well as the slot count.

Open the [online viewer](https://isakwong.github.io/code-pixel-art/) or local [viewer/index.html](viewer/index.html). Switch between scenes and sprites, or drop in a transparent PNG to judge ground contact. Adjust directional shadows and contact ambient occlusion (AO) separately. Hold Space to compare with the unlit image. Avoid adding shadows to art with baked shadows. Reproduce slot mappings with `draw --palette`. Use approximate recoloring for exploration only. Exports include the background and lighting, so deliver source files separately. The offline viewer bundles [Three.js](vendor/three/ORIGIN) and its [MIT license](vendor/three/LICENSE).

## Try the example scenes

### Night Cat Street and Rooftop Cat

[Open the two side views](viewer/index.html#neonroof) at 512 × 288. Compare [three palettes with 65 slots](examples/neonroof/preview/compare.png) while keeping each scene’s [prompt and layout](examples/neonroof/map.json) fixed. Turn off City lighting (城市光影) to inspect the raw pixels, then examine the signs, windows, and canal. Use the [atlas manifest](examples/neonroof/preview/atlas.json) to extract 48 × 48 sprites. Run `python "<skill-dir>/examples/neonroof/scene.py" --out demo/neonroof` for the base scenes, sheets, and layered sources.

### Blue Algae Grotto

[Open the cave](viewer/index.html#grotto) for a 16 PPU side view, 8 × 8 ledges, and [individual sprites](examples/grotto/preview/objects-x3.png). Run `python "<skill-dir>/examples/grotto/scene.py" --out demo/grotto` for the scene, layered files, and water mask. Objects after the water in the [draw order](examples/grotto/map.json) occlude reflections. Inspect the [base scene](examples/grotto/preview/scene.png) and toggle local glow and reflections independently. Validate palette membership on the source pixels before lighting.

### Rooftop Seed Shop

[Open the shop](viewer/index.html#seedshop) to inspect 64 × 32 diamond tiles at 32 PPU with [Pear36](palettes/world/pear36.gpl) materials. Run `python "<skill-dir>/examples/seedshop/scene.py" --out demo/seedshop` for the layered scene, individual sprites, transparent atlas, and lighting masks.

The [layout](examples/seedshop/map.json) lists `[asset,u,v,z]` in draw order. From `origin`, offset each anchor by `u-v` to the right and `floor((u+v)/2)-z` down. Each tile adds 32 to u or v. The z value is the height above the floor in pixels. Furniture `tops` specify local origins, spans along both axes, and surface heights. Each `feet` entry gives a screen offset from the anchor and a contact radius. Check the [base image](examples/seedshop/preview/scene.png) and [atlas](examples/seedshop/preview/atlas.json) before adjusting the window light and AO. Try `draw --material wood=brass` on the [seedling rack](examples/seedshop/objects/rack.pixelspec.json).

### Whale Port

[Whale Port](viewer/index.html#whaleport) uses one [prompt and layout](examples/whaleport/map.json) across [four 64-color palettes](examples/whaleport/preview/full.png) and [four limited palettes](examples/whaleport/preview/limited.png). Follow draw order and anchors to preserve platform heights. Choose Atlas (图集) to inspect [40 sprites](examples/whaleport/preview/objects-x4.png) and use the [manifest](examples/whaleport/preview/atlas.json) to extract 32 × 32 cells. The scene keeps its painted lighting. Individual sprites support shadows and AO.

```sh
python "<skill-dir>/examples/whaleport/scene.py" --out demo/whaleport
python "<skill-dir>/viewer/pack.py"
```

The first command generates scenes, transparent sheets, and layered files per palette. The second rebuilds the offline viewer data after you edit the bundled examples.

### Woodland Cottage

[Woodland Cottage](examples/woodland/preview/scene-x4.png) includes [project settings](examples/woodland/project.json), [day and night palettes plus six mapped palettes](examples/woodland/palettes/), [tiles](examples/woodland/tiles/), [props](examples/woodland/objects/), and a [map](examples/woodland/map.json). Generate the day, night, and maple versions on a 20 × 12 grid at 16 PPU. Use the target project’s scale and master palette for new art.

```sh
python "<skill-dir>/examples/woodland/scene.py" --out demo/woodland
python "<tool>" draw "<skill-dir>/examples/woodland/objects/oak.pixelspec.json" --project "<skill-dir>/examples/woodland" --material leaves=maple --out demo/oak
```

For a full swap, pass the same `--palette` to `draw` and `verify`. For selected materials, pass `--material old=new` to `draw`. Check the [recoloring rules](references/workflow.md#recoloring), native-size pixels, untouched regions, and transparency. Test ground tiles together at corners before placing objects by `anchor_px` and draw order.

## Try multiple themes in a new project

Run the following in an empty project. The [chest example](examples/chest.pixelspec.json) uses the sample master palette created by `init`. When supplying a custom master palette, configure its materials first. The default `--project` directory is `Art`.

```sh
python "<tool>" init --ppu 16 --tile-size 16 16 --theme tower --theme harbor
python "<tool>" check
python "<tool>" draw "<skill-dir>/examples/chest.pixelspec.json" --theme tower --theme harbor --out Art/out/chest-01
```

Both themes initially inherit the shared materials. Before drawing, copy the [cool wood sample](examples/wood.json) to `Art/themes/harbor/materials/wood.json` to compare two woods and two trim variants. Choose a new output path on every run. Inspect `preview-x1.png` and `preview-x4.png` and use `report.json` to match each row to its source.
