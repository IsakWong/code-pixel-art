# Projects and materials

**English** · [简体中文](project.zh-CN.md)

## Check the project first

Look for `project.json`, a master palette, materials, approved assets, and editable sources in the art directory. Check world pixel density, tile size, character height, perspective, materials, light direction, and outlines. Use the project’s separate specifications for screen UI, effects, and masks. To create a new art directory, run the following commands. Quote paths that contain spaces. Unicode paths are supported.

```sh
python "<tool>" init --project Art --ppu 32 --tile-size 16 16 --perspective side-view --theme forest --theme ruins
python "<tool>" add-theme winter --project Art
python "<tool>" check --project Art --theme forest
```

`--ppu` sets pixels per world unit and `--tile-size` gives the pixel width and height of a tile. In this example, a 16-pixel tile spans half a world unit. A sprite may extend beyond its footprint. Preserve its native size and check import PPU, parent scale, filtering, and ground contact in the engine.

- Use `init` in an empty directory. With `--master <file.gpl>` it copies that palette and leaves material definitions to the project. Otherwise it creates an editable sample palette and materials for wood, brass, jade, and slate.
- For existing projects, point the settings below to the current files. Preserve the directory structure and palettes. Use `add-theme` for a new theme. The tool discovers each `themes/<name>/theme.json` automatically.
- Keep reproducible inputs in `drafts/`, shared reference art in `references/`, and theme-specific reference art in `themes/<name>/references/`. Keep references read-only. Follow the project’s conventions for output and final sources.

## Shared settings

Save the following structure in `project.json`.

```json
{
  "version": 1,
  "world": {
    "ppu": 32,
    "tileSize": [16, 16],
    "perspective": "side-view",
    "outline": "none",
    "filter": "nearest"
  },
  "palette": {
    "master": "palettes/world-master.gpl",
    "materials": "materials",
    "shading": "fixed-hs"
  },
  "output": {"previewScale": 4}
}
```

All configuration paths are relative to the art directory. Themes share the same world scale. Perspective, lighting, outlines, and filtering guide the artist or agent. The tool leaves geometry and engine settings unchanged. Preview magnification has no effect on the source file.

## Theme inheritance

A file such as `themes/forest/theme.json` can contain art direction and a reference directory. Optional `palette` entries override the shared settings by key.

```json
{
  "description": "Deep green canopies and muted stone walls. Reserve warm accents for interactable objects.",
  "lighting": "Diffuse light from the upper left. Light the leaves in clusters.",
  "references": "themes/forest/references"
}
```

- Each theme loads the shared materials, then replaces an entire material when a file with the same name exists in `themes/<name>/materials/`. For a theme with its own master palette, set both `palette.master` and `palette.materials` to keep its colors together.
- `draw --theme` takes precedence over the top-level `theme` in an asset. With a single theme, you may omit the flag. With multiple themes and no selection, the tool asks you to choose. Repeat `--theme` to render several at once. Each invocation selects its own themes.
- Use `variants` for color options on one asset, such as the corner trim on a chest. A change to the wood material affects all wood in that theme on the next render. Regenerate candidates after a material change. Existing source files stay intact.

## Master palettes and materials

Store the master palette in GIMP Palette (GPL) format. The filename identifies a material. For example, `wood.json` can contain this ramp.

```json
{"occlusion": "#24140C", "shadow": "#5A321E", "base": "#905030", "highlight": "#C66E42"}
```

Order the four shades from darkest to lightest. You can also supply `wood.gpl` or `mat-wood.gpl` in that order. Additional slots become `accent1`, `accent2`, and so on. A matching JSON file whose `file` points to that GPL serves as an index, so the loader reads the palette once. Reference slots as `@wood.base` or `@wood.accent1`. Base and accent colors must appear in the master palette.

| Shading rule | Allowed colors for opaque pixels |
|---|---|
| `strict` | Exact master palette colors |
| `fixed-hs` | Master colors and shades obtained by changing only HSV value, allowing for 8-bit quantization |
| `manual` | Master colors and explicitly configured material shades, including hue shifts |

For color studies, see [Recoloring](workflow.md#recoloring). Shades outside the master palette have no fixed slot. With `fixed-hs`, an explicit material shade can be recomputed from its original brightness ratio and the new base hue and saturation. Unmapped literal colors raise an error. For custom off-palette shades under `manual`, give the theme its own palette and material overrides.

Validation checks whether a color is allowed. Several base colors can produce the same dark shade. Inspect the layer and the surface to confirm which material it belongs to.
