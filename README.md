# code-pixel-art

**English** · [简体中文](README.zh-CN.md)   |   [Live demo](https://isakwong.github.io/code-pixel-art/) · [Key concepts](#key-concepts) · [Install the skill](#install-the-skill) · [Draw your first chest](#draw-your-first-chest) · [Use reference images](#use-reference-images) · [PPU and palettes](#ppu-and-palettes)

**pixel-art** is a skill for Codex and Claude Code. Describe a sprite, tile, scene, or animation. You can also attach reference images and tell the agent which shapes and stylistic details to use. The skill exports layered Aseprite files and transparent PNGs that match your project’s palette and pixel density.

## Demos

Click a scene to open the interactive viewer. Hold Space to see the original pixels and release to restore the lighting. You can export and recolor each sprite separately.

<table>
<tr>
<th width="50%">

**[Night Cat Street](https://isakwong.github.io/code-pixel-art/#neonroof)** · [512×288 PNG](pixel-art/examples/neonroof/preview/moon/scene.png) · [3 palettes](pixel-art/examples/neonroof/preview/compare.png)

</th>
<th width="50%">

**[Blue Algae Grotto](https://isakwong.github.io/code-pixel-art/#grotto)** · [384×216 PNG](pixel-art/examples/grotto/preview/scene.png) · [16 colors](pixel-art/examples/grotto/preview/scene-x3.png)

</th>
</tr>
<tr>
<td width="50%" valign="top">

[![A train passes a record shop and a noodle bar. Neon signs reflect in the canal.](pixel-art/examples/neonroof/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#neonroof)

![Twelve street sprites including a pedestrian, two cats, a vending machine, and a lantern](pixel-art/examples/neonroof/preview/objects-x3.png)

[12 sprites](pixel-art/examples/neonroof/objects/) · [Transparent sheet](pixel-art/examples/neonroof/preview/moon/objects.png) · [Frames and anchors](pixel-art/examples/neonroof/preview/atlas.json)

Both cats use anchor `(24, 46)` in a 48 × 48 cell, so their feet stay put when you swap them.

</td>
<td width="50%" valign="top">

[![Glowing algae and brass lamps light a waterfall. A winch is reflected in the pool.](pixel-art/examples/grotto/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#grotto)

![Individual algae, lantern, winch, buoy, platform, and ledge tiles from the grotto](pixel-art/examples/grotto/preview/sprites-x3.png)

[17 props](pixel-art/examples/grotto/objects/) · [3 ledge tiles](pixel-art/examples/grotto/tiles/) · [Water mask](pixel-art/examples/grotto/preview/water.png)

</td>
</tr>
</table>

Try isometric window lighting in [Rooftop Seed Shop](https://isakwong.github.io/code-pixel-art/#seedshop) or switch from day to night in [Woodland Cottage](https://isakwong.github.io/code-pixel-art/#woodland). [Offline viewer and example files](#offline-viewer-and-example-files)

## Key concepts

The same wooden chest can have warm brown boards in a tower and cool blue boards in a harbor. Both versions use [one chest design](pixel-art/examples/chest.pixelspec.json) and keep the same size, shape, and latch animation.

| Concept | How it applies to the chest |
| --- | --- |
| **Master palette** | The project’s shared set of base colors. The starter palette provides 16 colors for wood, brass, jade, and slate. |
| **Material palette** | Assigns colors to roles within one material. Wood has four shades for occlusion, shadow, base, and highlight. The boards reference `@wood.base` to pick up the material’s base color. |
| **Pixels per unit (PPU)** | How many source pixels span one world unit. At 16 PPU, the 16 × 16 chest canvas covers one world unit on each side. |
| **Theme** | Art settings shared by a group of scenes. A theme inherits project defaults and can override the master palette or individual materials. Change just the harbor wood and every prop that uses it gets the new colors on its next render. |
| **Variant** | A color choice for a single asset. Switching the chest’s corner plates between brass and jade leaves the other props unchanged. |

## Install the skill

Open a terminal at the **root of your game project** and run the two commands for your agent. Use Python 3.10+ for drawing. The [Skills CLI](https://github.com/vercel-labs/skills) installer also needs Git and Node.js 22.20+. Rendering runs locally in Python without Aseprite or a game engine.

### Codex

```sh
npx skills@latest add IsakWong/code-pixel-art --skill pixel-art -a codex -y
python -m pip install -r .agents/skills/pixel-art/requirements.txt
```

### Claude Code

```sh
npx skills@latest add IsakWong/code-pixel-art --skill pixel-art -a claude-code -y
python -m pip install -r .claude/skills/pixel-art/requirements.txt
```

Run `npx skills@latest list` and look for `pixel-art`. Start a new chat in the project. To update the project copy later, run `npx skills@latest update pixel-art -p`.

<details>
<summary>Install without Node.js using Codex chat or a manual copy</summary>

**Codex user install** — Send this in a Codex chat.

```text
$skill-installer install https://github.com/IsakWong/code-pixel-art/tree/main/pixel-art
```

**Manual install** — [Download the ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip) and extract it. Copy the entire [pixel-art](pixel-art/) folder into your project’s `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. Keep `vendor/` and its licenses.

For either method, run `python -m pip install -r requirements.txt` inside the installed `pixel-art/` folder. Use that same Python environment when drawing. The Codex user install defaults to `~/.codex/skills/pixel-art/`.

</details>

## Draw your first chest

Send these three prompts to **Codex** in order. In **Claude Code**, replace the initial `$pixel-art` with `/pixel-art`. The same skill handles English and Chinese requests.

### 1. Initialize a project

```text
$pixel-art Set up a top-down project in an empty Art folder.
Use 16 PPU, 16×16 tiles, the starter palette, and two themes named tower and harbor.
Check the configuration and tell me which materials are available.
```

At 16 PPU, a 16 × 16 tile measures one world unit on each side. You’ll get `Art/project.json`, a 16-color master palette, and four material palettes for wood, brass, jade, and slate. Both themes start with the same colors.

**Already have a project?** Skip initialization. Ask the skill to check your existing `Art/project.json` and use its PPU, themes, and palettes.

### 2. Render the animated chest

```text
$pixel-art Copy the skill’s examples/chest.pixelspec.json into Art/drafts/.
Render only the brass variant in the tower theme. Keep the Idle loop with the flashing latch.
Save the layered source, transparent PNGs, and previews to Art/out/chest/.
```

The [chest PixelSpec](pixel-art/examples/chest.pixelspec.json) records pixels, layers, material references, and frame timings in JSON. Open `Art/out/chest/preview-x4.png` to see all three frames. In `Art/out/chest/tower/01/`, `source.aseprite` has separate layers for the body, corner plates, and latch. The native-size frames run from `001.png` to `003.png`.

### 3. Change only the wood

```text
$pixel-art Copy the skill’s examples/wood.json to Art/themes/harbor/materials/wood.json.
Render the same brass chest in tower and then harbor. Save both to Art/out/compare/.
Check that the brass corners, anchor, and frame timings match.
```

![The top chest has warm brown wood and the bottom one has cool blue wood. Both latches flash in the middle frame.](docs/chest-themes.png)

In `Art/out/compare/preview-x4.png`, the top row shows warm brown `tower` wood and the bottom row shows cool blue `harbor` wood. Both latches flash in the second frame. Use a fresh output folder for each run to keep earlier results.

For an original sprite, describe the size, materials, and movement you want.

```text
$pixel-art Draw a 16×24 lantern for tower using the same brass as the chest.
Separate the handle, frame, and flame into layers. Animate only the flame.
Give me a native-size preview and the layered source.
```

## Use reference images

Attach images to your chat or save them in `Art/references/` and give the agent the filenames. Specify what to borrow from each image and which project settings to keep. These examples use the themes from the chest tutorial. In Claude Code, replace `$pixel-art` with `/pixel-art`.

### Match the project style with one reference

Upload an approved prop from your project and ask the agent to design another object for the same scene.

```text
$pixel-art Use the attached prop as a style reference for a 16×24 brass lantern in tower.
Match its top-down angle, outline weight, and light direction. Use the project's brass for the frame.
Show the lantern beside the original prop on the same floor at 1× and 4× with nearest-neighbor scaling.
Save a layered Aseprite file and a transparent PNG.
```

### Combine styles from multiple references

For example, upload a jellyfish photo and a picture of a vintage brass lamp. Use the first for the silhouette and the second for construction and metal highlights.

```text
$pixel-art Design a 16×24 jellyfish lantern for harbor at 16 PPU.
Use the jellyfish bell in image 1 as the lampshade silhouette. Turn the tentacles into three short tassels.
Use the brass ring, rivets, and narrow highlights from image 2. Use brass for the frame and jade for the light.
Keep the harbor perspective and palette. Show the silhouette at 1× first.
Draw the ring, shade, light, and tassels on separate layers.
Deliver the PixelSpec, layered Aseprite file, transparent PNG, and a 4× preview.
```

## PPU and palettes

### How big is a tile?

**Pixels per unit (PPU)** tells you how many source pixels span one world unit. Divide a sprite’s size in pixels by its PPU to get its size in the game world.

| Project setting | 16 × 16 px floor tile | 16 × 24 px lantern |
| --- | --- | --- |
| 16 PPU | 1 × 1 world unit | 1 × 1.5 world units |
| 32 PPU | 0.5 × 0.5 world units | 0.5 × 0.75 world units |

**Tile size** sets the pixel dimensions of one grid cell. A prop can extend beyond that cell. Use the lantern’s **anchor** to align its base with the ground. A 4× preview magnifies the details for inspection. Check the import PPU and transform scale in your engine.

### How does the wood change color on its own?

`tower` uses the shared `Art/materials/wood.json`. The `harbor` theme overrides it with its own [wood.json](pixel-art/examples/wood.json). At render time, each material reference in the design takes its color from the selected theme.

| Wood shade | PixelSpec reference | Tower (`tower`) | Harbor (`harbor`) |
| --- | --- | --- | --- |
| Occlusion | `@wood.occlusion` | `#24140C` | `#101622` |
| Shadow | `@wood.shadow` | `#5A321E` | `#283755` |
| Base | `@wood.base` | `#905030` | `#405888` |
| Highlight | `@wood.highlight` | `#C66E42` | `#5879BB` |

The corner plates use their own color references, such as `@brass.base` or `@jade.base`, so changing the wood leaves them untouched.

### Choose and swap palettes

Open [Night Cat Street](https://isakwong.github.io/code-pixel-art/#neonroof), turn off City lighting (城市光影), and switch palettes in the palette menu (色盘). The left column shows Night Cat Street and the right shows the rooftop cat. Within each column, only the palette changes. Sprites, placement, and anchors stay the same.

[![Night Cat Street on the left and the rooftop cat on the right, in Blue Moon, Magenta Neon, and Apricot Dawn from top to bottom](pixel-art/examples/neonroof/preview/compare.png)](https://isakwong.github.io/code-pixel-art/#neonroof)

| Row | Palette | Sky color `@sky.base` | What to look for |
| --- | --- | --- | --- |
| Top | [Blue Moon](pixel-art/examples/neonroof/palettes/moon.gpl) | `#1A1D4B` | A deep blue sky sets off the cool moonlight and warm noodle shop lights. |
| Middle | [Magenta Neon](pixel-art/examples/neonroof/palettes/pulse.gpl) | `#551060` | The skyline turns magenta, making the cyan signs stand out. |
| Bottom | [Apricot Dawn](pixel-art/examples/neonroof/palettes/dawn.gpl) | `#CFA99E` | The sky turns pale apricot and shadows on the rooftops and streets lighten. |

A **full palette swap** maps colors by position. Night Cat Street uses `moon.gpl` as its master palette. All three palettes assign the same roles to the same 65 slots. The [sky design](pixel-art/examples/neonroof/scenery/horizon.pixelspec.json) always references `@sky.base`, which takes the color shown in the table. Keep the slot count and order when making a replacement palette.

For a **new project**, choose a master palette from the [palette catalog](pixel-art/palettes/README.md). It lists scene palettes, nine CC0 palettes by Paleto, and 41 external sources. Initialization copies your GIMP Palette file, including comments, to `Art/palettes/world-master.gpl`. To draw the sample chest, ask the skill to define `wood`, `brass`, and `jade` from that palette.

## Offline viewer and example files

[Open the live viewer](https://isakwong.github.io/code-pixel-art/) or [download the ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip), extract it, and open [pixel-art/viewer/index.html](pixel-art/viewer/index.html). The viewer includes Three.js and the scene data. It runs without a local server.

- **Inspect a sprite.** Drop in a PNG up to 2048 × 2048 pixels. Switch between a scene floor, transparency, and gray. Adjust directional shadows and contact ambient occlusion (AO) separately. Files stay in the browser.
- **Export a preview.** The PNG includes the current background and lighting and omits the grid and controls. For a strict palette, use the unlit original. For transparent sprite frames, use the skill’s output folder.

<details>
<summary>Night Cat Street and Blue Algae Grotto · Layout, lighting, and reflections</summary>

[Night Cat Street](https://isakwong.github.io/code-pixel-art/#neonroof) and the [rooftop cat](pixel-art/examples/neonroof/preview/moon/roof.png) share a [file of prompts and layouts](pixel-art/examples/neonroof/map.json). Switch between Blue Moon, Magenta Neon, and Apricot Dawn in the palette menu (色盘). The [three GPL files](pixel-art/examples/neonroof/palettes/) share 65 slots. Disable City lighting (城市光影) to export the original colors.

[Blue Algae Grotto](https://isakwong.github.io/code-pixel-art/#grotto) contains a single [winch](pixel-art/examples/grotto/objects/spindle.pixelspec.json). The viewer uses a water mask to reflect it. The [draw order](pixel-art/examples/grotto/map.json) puts the buoy and pillars in front of the water. Choose Sprite (精灵) and Shallow pool (浅潭) to isolate a reflection. [Five-column sprite sheet](pixel-art/examples/grotto/preview/objects-x3.png)

</details>

<details>
<summary>Rooftop Seed Shop · A 2∶1 isometric scene with 29 assets</summary>

[![Light filters through vines onto a workbench beside a seedling rack and a glass cloche](pixel-art/examples/seedshop/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#seedshop)

![Seed shop sprites including a workbench, seedling rack, drawers, seed bags, glass cloche, floor tiles, and sign](pixel-art/examples/seedshop/preview/objects-x3.png)

[448 × 352 original](pixel-art/examples/seedshop/preview/scene.png) · [Transparent sheet](pixel-art/examples/seedshop/preview/objects.png) · [Frames and anchors](pixel-art/examples/seedshop/preview/atlas.json) · [Layout](pixel-art/examples/seedshop/map.json)

The scene uses 32 PPU. Three 64 × 32 diamond tiles form the 6 × 6 floor. Toggle the grid to see the axes, then adjust the light angle and shadow length to move the window pattern across the floor, table, and cabinets.

</details>

<details>
<summary>Woodland Cottage · Top-down tiles and sprite placement</summary>

[![A wooden bridge crosses a stream on the path to a red-roofed cottage](pixel-art/examples/woodland/preview/scene-x4.png)](https://isakwong.github.io/code-pixel-art/#woodland)

**19 sprites and 3 terrain sets** · [Prop sources](pixel-art/examples/woodland/objects/) · [Tile sources](pixel-art/examples/woodland/tiles/)

![The cottage, trees, sign, fence, bridge, and grass, path, and riverbank tiles](pixel-art/examples/woodland/preview/sprites-x3.png)

The viewer lets you inspect all 22 assets above. The [original scene](pixel-art/examples/woodland/preview/scene.png) includes two extra shadow sprites. It uses 16 × 16 tiles on a 20 × 12 grid.

In the [map](pixel-art/examples/woodland/map.json), `ground` uses `.` for grass, `+` for paths, and `~` for water. The [scene script](pixel-art/examples/woodland/scene.py) chooses transition tiles from the four corners. The `objects` list uses pixel anchors measured from the top left. The script sorts them by anchor height. See the [cottage](pixel-art/examples/woodland/objects/cottage.pixelspec.json), [bridge](pixel-art/examples/woodland/objects/bridge.pixelspec.json), and [oak](pixel-art/examples/woodland/objects/oak.pixelspec.json).

[![Woodland Cottage with a full night palette on the left and autumn leaves on the right](pixel-art/examples/woodland/preview/swaps.png)](https://isakwong.github.io/code-pixel-art/#woodland)

On the left, the [day palette](pixel-art/examples/woodland/palettes/day.gpl) maps to the [night palette](pixel-art/examples/woodland/palettes/night.gpl) across all 55 slots. On the right, `leaves=maple` recolors only the oaks, hazels, and shrubs. [Cherry blossoms](pixel-art/examples/woodland/objects/cherry.pixelspec.json), pine needles, water, lilies, and roofs keep their colors. Keep the PixelSpec for material swaps. A flattened PNG has no material names.

Beyond the [day and night palettes](pixel-art/examples/woodland/palettes/), use approximate recoloring (近似换色) to preview colors by RGB distance. Download the native-size [night](pixel-art/examples/woodland/preview/night.png) or [maple](pixel-art/examples/woodland/preview/maple.png) PNG.

</details>

<details>
<summary>Command line · Rebuild the scenes, export individual sprites, and run tests</summary>

Run these commands from the root of a downloaded or cloned repository. Install the dependencies once and choose a scene. Use a fresh output folder on each run.

```sh
python -m pip install -r pixel-art/requirements.txt
python pixel-art/examples/neonroof/scene.py --out demo/neonroof
python pixel-art/examples/grotto/scene.py --out demo/grotto
python pixel-art/examples/seedshop/scene.py --out demo/seedshop
python pixel-art/examples/woodland/scene.py --out demo/woodland
```

Each sprite folder contains a transparent `001.png` and a layered `source.aseprite`. All paths below are relative to the scene’s output directory.

| Scene | Scene or comparison | Sprite folder |
| --- | --- | --- |
| Night Cat Street | `sources/moon/scene.aseprite` and `sources/moon/roof.aseprite` | Cat `sources/moon/cat/city/01/` |
| Blue Algae Grotto | `scene.png` and `water.png` | Winch `sources/spindle/cavern/01/` |
| Rooftop Seed Shop | `sources/scene.aseprite` | Seedling rack `sources/rack/solarium/01/` |
| Woodland Cottage | `day/scene-x4.png` and `swaps.png` | Cottage `day/cottage/forest/01/` |

These commands apply a material swap to the oak and a full palette swap to the cottage.

```sh
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/oak.pixelspec.json --project pixel-art/examples/woodland --material leaves=maple --out demo/oak
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/cottage.pixelspec.json --project pixel-art/examples/woodland --palette pixel-art/examples/woodland/palettes/night.gpl --out demo/cottage
```

After editing examples, run `python pixel-art/viewer/pack.py` to rebuild the offline viewer data. Run `python -m unittest discover -s pixel-art/tests` to test the tools.

</details>

## Documentation

[Skill guide](pixel-art/SKILL.md) · [Projects and materials](pixel-art/references/project.md) · [Drawing and review](pixel-art/references/art.md) · [PixelSpec and commands](pixel-art/references/workflow.md) · [Viewer screenshot](pixel-art/viewer/preview.png)

The default entry point directs Chinese requests to [SKILL.zh-CN.md](pixel-art/SKILL.zh-CN.md). For Chinese labels in the Codex skill picker, copy the contents of [openai.zh-CN.yaml](pixel-art/agents/openai.zh-CN.yaml) into [openai.yaml](pixel-art/agents/openai.yaml) in the installed copy.

## Credits and licenses

The [MIT license](LICENSE) covers our original code and documentation text. The author reserves rights to the original examples, images and palettes. You may try, edit, recolor and export them to evaluate the tool. Use in other projects, redistribution or sale requires separate permission. See the [asset terms and third-party notices](pixel-art/NOTICE.txt).

- The codeart2d renderer comes from [Agent Sprite Forge v0.7.0](https://github.com/0x0funky/agent-sprite-forge/tree/v0.7.0/skills/codeart2d). See its [origin](pixel-art/vendor/codeart2d/ORIGIN) and [MIT license](pixel-art/vendor/codeart2d/LICENSE).
- The viewer uses [Three.js r180](pixel-art/vendor/three/ORIGIN) under its [MIT license](pixel-art/vendor/three/LICENSE).
- Rooftop Seed Shop uses our original [Greenhouse Morning](pixel-art/examples/seedshop/palettes/solarium.gpl) palette. Blue Algae Grotto uses Paleto’s [Underwater Ruins](https://lospec.com/palette-list/underwater-ruins). Woodland Cottage at night uses some colors from [Deep Sea](https://lospec.com/palette-list/deep-sea). Paleto marks all nine bundled palettes as CC0.
- The viewer lists [external palettes](pixel-art/palettes/README.md#external-palette-sources) as source links only. Check the creator’s terms before use.
