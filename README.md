# code-pixel-art

**English** · [简体中文](README.zh-CN.md)

`$pixel-art` turns PixelSpec JSON into scenes, sprites, and frame-by-frame animations. Export layered Aseprite files and transparent PNGs. Recolor individual sprites while keeping their layers and anchors intact.

**[Explore Night Cat Street](https://isakwong.github.io/code-pixel-art/#neonroof)** · **[Explore Blue Algae Grotto](https://isakwong.github.io/code-pixel-art/#grotto)** · [Download ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip) · [50 palettes](pixel-art/palettes/README.md) · [Skill guide](pixel-art/SKILL.md)

Click either featured scene to open the interactive viewer. **Hold Space to see the original pixels. Release to restore the lighting.**

## [Night Cat Street](https://isakwong.github.io/code-pixel-art/#neonroof)

[![A train passes between a record shop and a noodle bar. Neon signs reflect in the canal.](pixel-art/examples/neonroof/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#neonroof)

**12 sprites** · 6 columns × 2 rows · 48 × 48 px per cell · [Transparent sheet](pixel-art/examples/neonroof/preview/moon/objects.png) · [Frames and anchors](pixel-art/examples/neonroof/preview/atlas.json) · [Sprite sources](pixel-art/examples/neonroof/objects/)

![Street and rooftop sprites in two rows. A pedestrian with an umbrella, two cats, a vending machine, a flower box, a menu board, an AC unit, a lantern, a potted plant, a crossing signal, a bin, and a crate.](pixel-art/examples/neonroof/preview/objects-x3.png)

The [rooftop cat](pixel-art/examples/neonroof/preview/moon/roof.png) and the [kitten](pixel-art/examples/neonroof/objects/kitten.pixelspec.json) outside the noodle bar share an anchor at `(24, 46)` within each cell. You can swap the two sprites without changing their placement coordinates.

[512 × 288 original](pixel-art/examples/neonroof/preview/moon/scene.png) · 16 PPU · [Compare three palettes](pixel-art/examples/neonroof/preview/compare.png) · [GPL files](pixel-art/examples/neonroof/palettes/) · [Prompts and layout](pixel-art/examples/neonroof/map.json)

## [Blue Algae Grotto](https://isakwong.github.io/code-pixel-art/#grotto)

[![Glowing algae and brass lamps light the platforms beside a waterfall. A winch is reflected in the pool.](pixel-art/examples/grotto/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#grotto)

**17 props and 3 tiles** · [Prop sources](pixel-art/examples/grotto/objects/) · [8 × 8 ledge tiles](pixel-art/examples/grotto/tiles/) · [Five-column sheet](pixel-art/examples/grotto/preview/objects-x3.png)

![Grotto sprites arranged by shape, including three sizes of umbrella algae, a stalactite, vines, a winch, a lantern, a chain, a buoy, rocks, a platform, aquatic plants, and three ledge tiles.](pixel-art/examples/grotto/preview/sprites-x3.png)

The [winch](pixel-art/examples/grotto/objects/spindle.pixelspec.json) on the right bank appears once in the artwork. The viewer generates its reflection using a [water mask](pixel-art/examples/grotto/preview/water.png). The [draw order](pixel-art/examples/grotto/map.json) places the buoy and pillars in front of the water. Choose Sprite (精灵) and Shallow pool (浅潭) to isolate one object and its reflection.

[384 × 216 original](pixel-art/examples/grotto/preview/scene.png) · 16 PPU · [Enlarged 16-color scene](pixel-art/examples/grotto/preview/scene-x3.png) · [Underwater Ruins palette](https://lospec.com/palette-list/underwater-ruins) by Paleto (CC0)

## More scenes

[Rooftop Seed Shop](https://isakwong.github.io/code-pixel-art/#seedshop) · [Woodland Cottage](https://isakwong.github.io/code-pixel-art/#woodland)

<details>
<summary>Rooftop Seed Shop · A 2∶1 isometric greenhouse with 29 assets</summary>

[Open the shop](https://isakwong.github.io/code-pixel-art/#seedshop) · [Original PNG](pixel-art/examples/seedshop/preview/scene.png)

![Light filters through vines onto a cedar workbench beside a seedling rack and a glass cloche](pixel-art/examples/seedshop/preview/effect-x3.png)

**29 props and tiles** · [Transparent sheet](pixel-art/examples/seedshop/preview/objects.png) · [Frames and anchors](pixel-art/examples/seedshop/preview/atlas.json)

![Seed shop sprites including a workbench, seedling rack, drawers, seed bags, a glass cloche, potted plants, floor tiles, an awning, and a sign.](pixel-art/examples/seedshop/preview/objects-x3.png)

The 448 × 352 scene uses 32 PPU and PineappleOnPizza’s [Pear36](https://lospec.com/palette-list/pear36) palette. Three 64 × 32 diamond tiles form a 6 × 6 wooden floor. Toggle the grid to inspect the axes, then switch to Atlas (图集) to check the bounds of all 29 assets.

Change the light angle and shadow length to see the window pattern move across the floor, table, and cabinets. Toggle window lighting, shadows, and contact AO separately. Hold Space to see the current palette without lighting. The Canvas 2D fallback retains the window pattern, shadows, and contact AO and omits light scattering.

</details>

<details>
<summary>Woodland Cottage · Top-down tiles, day and night, and selective recoloring</summary>

![A wooden bridge crosses a stream on the path to a red-roofed cottage](pixel-art/examples/woodland/preview/scene-x4.png)

**18 sprites and 3 terrain sets** · [Prop sources](pixel-art/examples/woodland/objects/) · [Tile sources](pixel-art/examples/woodland/tiles/)

![Cottage, trees, sign, fence, bridge, small plants, stones, ripples, and the grass, path, and riverbank tile sets.](pixel-art/examples/woodland/preview/sprites-x3.png)

[Woodland Cottage](https://isakwong.github.io/code-pixel-art/#woodland) uses 16 × 16 tiles on a 20 × 12 grid. The viewer lets you inspect all 21 assets above. Two additional shadow sprites appear in the [original scene](pixel-art/examples/woodland/preview/scene.png). See the [map](pixel-art/examples/woodland/map.json) for placement coordinates.

![Full night palette on the left and autumn leaves on the right](pixel-art/examples/woodland/preview/swaps.png)

The [night palette](pixel-art/examples/woodland/palettes/night.gpl) replaces all 55 slots and warms the windows. On the right, `leaves=maple` changes only broadleaf trees and shrubs. Pine needles, water, lilies, and roofs keep their colors. Download the [night](pixel-art/examples/woodland/preview/night.png) or [maple](pixel-art/examples/woodland/preview/maple.png) PNG at native size.

The [catalog](pixel-art/palettes/README.md) includes 50 master palettes from Lospec and Aseprite. The woodland scene also includes [55-slot mappings](pixel-art/examples/woodland/palettes/) for ENDESGA 32, AAP-64, Apollo, Lospec500, Resurrect 64, and Sweetie 16. Mapped presets (映射) reproduce the matching GPL file. Approximate recoloring (近似换色) uses RGB distance. Imported PNGs contain no material information.

</details>

## Using the viewer

[Open the Three.js viewer](https://isakwong.github.io/code-pixel-art/) or [download the ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip), extract it, and open [pixel-art/viewer/index.html](pixel-art/viewer/index.html). The offline viewer bundles Three.js and the example data. It runs without Node.js or a local server.

- **Night Cat Street.** Switch between Blue Moon, Magenta Neon, and Apricot Dawn in the palette menu (色盘). All three share 65 material slots. Adjust neon glow and window light under City lighting (城市光影), then toggle the pulsing signs and ripples.
- **Blue Algae Grotto.** Pause ripples (水波动画) and toggle glow (局部发光) and reflections (水面倒影) separately. Lighting blends additional colors into the preview. Use the original scene above for a strict 16-color image.
- **Compare** by holding Space or the 按住对比 button. If you just adjusted a control, click the canvas first. To export Night Cat Street in its original palette, disable City lighting. Browsers without WebGL 2 show the unlit street.
- **Inspect a sprite** by dropping in a PNG up to 2048 × 2048. The file stays in your browser. Switch between the scene floor, a transparent background, and gray. Adjust directional shadows and contact ambient occlusion (AO) independently.
- **Export a PNG** at native resolution with the current background and lighting. The export excludes the grid and controls. Sprite canvases include room for shadows. Check lighting and draw order again in the target engine.

[Viewer screenshot](pixel-art/viewer/preview.png) · [Palette catalog and sources](pixel-art/palettes/README.md)

## Generate the scenes

Run these commands from the repository root with Python 3.10 or later. Install Pillow and NumPy once, then choose a scene. Use a fresh output path for each run. You can generate the files without Aseprite or a game engine installed.

```sh
python -m pip install -r pixel-art/requirements.txt
python pixel-art/examples/neonroof/scene.py --out demo/neonroof
python pixel-art/examples/grotto/scene.py --out demo/grotto
python pixel-art/examples/woodland/scene.py --out demo/woodland
python pixel-art/examples/seedshop/scene.py --out demo/seedshop
```

- **Night Cat Street** writes images, sheets, and palette comparisons to `demo/neonroof/preview/`. Each `demo/neonroof/sources/<palette>/` contains `scene.aseprite` and `roof.aseprite`. For the rooftop cat in Blue Moon, open `demo/neonroof/sources/moon/cat/city/01/`.
- **Blue Algae Grotto** writes the scene and water mask to `demo/grotto/scene.png` and `demo/grotto/water.png`. For the winch, open `demo/grotto/sources/spindle/cavern/01/`.

Each sprite directory contains a transparent `001.png` and a layered `source.aseprite`. Replace `cat` or `spindle` with another asset name to find its files.

<details>
<summary>More output paths, map editing, and recoloring commands</summary>

**Rooftop Seed Shop** saves the full scene in `demo/seedshop/sources/scene.aseprite` and individual sprites under `demo/seedshop/sources/` in each asset’s `<asset>/solarium/01/` folder. Edit the [layout](pixel-art/examples/seedshop/map.json) and regenerate to update the atlas, window mask, and surface heights used for lighting.

**Woodland Cottage** writes `demo/woodland/day/scene-x4.png` and `demo/woodland/swaps.png`. The `day`, `night`, and `maple` folders hold individual PNGs, layered sources such as `day/cottage/forest/01/source.aseprite`, and reports.

- Edit [map.json](pixel-art/examples/woodland/map.json) to change the layout. In `ground`, each character marks a grid point. Use `.` for grass, `+` for a path, and `~` for water. The [scene script](pixel-art/examples/woodland/scene.py) assigns the four corners weights of 1, 2, 4, and 8 clockwise from the top left to select a 16 × 16 transition tile.
- Set `objects` anchors in native pixels from the top left, with x increasing rightward and y downward. The script sorts objects by anchor height. Inspect the [cottage](pixel-art/examples/woodland/objects/cottage.pixelspec.json), [bridge](pixel-art/examples/woodland/objects/bridge.pixelspec.json), and [oak](pixel-art/examples/woodland/objects/oak.pixelspec.json) to see shapes, layers, and anchors.
- Try one of the commands below to recolor leaves or replace the entire cottage palette. Both methods can be combined. See [Projects and materials](pixel-art/references/project.md).

```sh
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/oak.pixelspec.json --project pixel-art/examples/woodland --material leaves=maple --out demo/oak
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/cottage.pixelspec.json --project pixel-art/examples/woodland --palette pixel-art/examples/woodland/palettes/night.gpl --out demo/cottage
```

</details>

After editing the bundled PixelSpecs, layouts, or GPL files, run `python pixel-art/viewer/pack.py` from the repository root to rebuild local viewer data. GitHub Pages serves the published preview from the `gh-pages` branch.

## Use the skill in your project

Copy the entire [pixel-art folder](pixel-art/) to your agent’s skills directory, such as `.codex/skills/pixel-art` or `.claude/skills/pixel-art` in your project. Keep `vendor/` and its licenses.

Both languages use the same `$pixel-art` entry point. [SKILL.md](pixel-art/SKILL.md) is the default and directs Chinese requests to the [Simplified Chinese guide](pixel-art/SKILL.zh-CN.md). For Chinese labels in the skill picker, copy the contents of [openai.zh-CN.yaml](pixel-art/agents/openai.zh-CN.yaml) into [openai.yaml](pixel-art/agents/openai.yaml) in your installed copy.

Create a fresh art directory with two themes.

```sh
python pixel-art/scripts/pixel_art.py init --project demo/Art --ppu 16 --tile-size 16 16 --theme tower --theme harbor
python pixel-art/scripts/pixel_art.py check --project demo/Art
```

Both themes initially inherit the same materials. Copy [wood.json](pixel-art/examples/wood.json) to `demo/Art/themes/harbor/materials/wood.json` and render the [chest animation](pixel-art/examples/chest.pixelspec.json) to compare the two woods. For an existing project, start with the [skill guide](pixel-art/SKILL.md) and [drawing workflow](pixel-art/references/workflow.md).

```sh
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/chest.pixelspec.json --project demo/Art --theme tower --theme harbor --out demo/chest
python -m unittest discover -s pixel-art/tests
```

## Credits

The bundled PixelSpecs draw Woodland Cottage. Its [day](pixel-art/examples/woodland/palettes/day.gpl) and [night](pixel-art/examples/woodland/palettes/night.gpl) palettes pair material slots and use selected colors from Paleto’s [Fantasy RPG](https://lospec.com/palette-list/fantasy-rpg) and [Deep Sea](https://lospec.com/palette-list/deep-sea) palettes on Lospec. The author released both source palettes under CC0. The remaining ramps were made for the scene.

The bundled codeart2d source comes from [Agent Sprite Forge v0.7.0](https://github.com/0x0funky/agent-sprite-forge/tree/v0.7.0/skills/codeart2d). See its [origin](pixel-art/vendor/codeart2d/ORIGIN) and [MIT license](pixel-art/vendor/codeart2d/LICENSE).

The viewer uses [Three.js r180](pixel-art/vendor/three/ORIGIN) under the [MIT license](pixel-art/vendor/three/LICENSE). See the [palette catalog](pixel-art/palettes/README.md) for individual credits, sources, and redistribution terms.
