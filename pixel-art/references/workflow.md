# PixelSpec inputs and outputs

**English** · [简体中文](workflow.zh-CN.md)

Run [pixel_art.py](../scripts/pixel_art.py) from your project root. In these examples, replace `<tool>` with the path to that script. Set `--project` to the art directory containing `project.json`. It defaults to `Art`.

## Describe an asset

Write a [PixelSpec](../vendor/codeart2d/references/schemas/codeart.schema.json) in JSON. The [chest](../examples/chest.pixelspec.json) demonstrates layers, variants, and a loop. This small plank uses three shades of wood.

```json
{
  "schema": "codeart2d.pixelspec.v1",
  "canvas": [8, 8],
  "anchor_px": [4, 7],
  "palette": {"w": "@wood.base", "h": "@wood.highlight", "s": "@wood.shadow"},
  "layers": [
    {"name": "Plank", "origin": [1, 2], "rows": ["hhhhhh", "wwwwww", "wwwwww", "ssssss"]}
  ]
}
```

- Write `rows` top to bottom with one character per pixel. A dot or space leaves the pixel transparent. For long runs, use `segments` such as `2.4w2.`. Set the top left with `origin`. Higher `z` values appear in front. Array order breaks ties. Transparent cells show lower layers. If a fully transparent paint color erases a lower layer and the layered file fails the round-trip check, generation stops.
- Use hex colors or material references in `palette` and `variants`. Variants can override only existing characters. Theme or material changes affect references. A full palette swap also maps literal hex colors with matching slots.
- Choose `none`, `solid`, or `selout` for `outline.mode`. An outer outline needs a one-pixel margin and a character assigned to `color`. Use `none` when the engine supplies the outline.
- Override `dx`, `dy`, `hidden`, `rows`, and other layer fields in `frames`. Arrange frames in `clips` by name or zero-based index. Use `duration_ms` or `ticks` with `tick_hz`. The default duration is 100 ms. Repeated poses retain their timing. Frames outside clips appear at the end. Clip names become Aseprite tags, and integer `anchor_px` coordinates become the pivot of a full-canvas `anchor` slice.

## Recoloring

Regenerate from PixelSpec to preserve layers, frames, and anchors. Two materials can share an RGB value in a flattened PNG. Check their source references to distinguish them.

- **Swap a palette** by running `draw` with `--palette <target.gpl>`. Each row of the theme master palette maps to the corresponding row of the target. Both must have the same length. Repeated source colors must map to the same target color. Pass the same palette to `verify`. Compare the [woodland day](../examples/woodland/palettes/day.gpl) and [night](../examples/woodland/palettes/night.gpl) files.
- **Swap a material** with `--material leaves=maple`. This resolves each `@leaves.<shade>` as `@maple.<shade>`. The [oak canopy](../examples/woodland/objects/oak.pixelspec.json) changes color while [lilies](../examples/woodland/objects/lily.pixelspec.json) using `@undergrowth` retain the original shade. Repeat the flag for different sources. Unknown materials, unused source names, and missing shades stop the render.
- **Combine both** to resolve material names first and palette slots second. This applies to the base table and `variants`. Transparency is preserved. The `palette` and `materials` fields in `report.json` record the operation. The tool validates the new files against the target palette and leaves the project configuration intact.

## Commands and results

```sh
python "<tool>" draw Art/drafts/box.pixelspec.json --theme forest --theme ruins --out Art/out/box-01
python "<tool>" verify Art/out/box-01/forest/01/source.aseprite --theme forest
python "<tool>" preview Art/drafts/original.png Art/out/box-01/forest/01/source.aseprite --background floor.png --out Art/out/review-01
python "<tool>" edit original.aseprite --frame 2 --layer Latch --image latch.png --out Art/out/box-edit.aseprite
```

- **Draw.** Set `--variants` to `all`, `base`, or comma-separated names. Each theme directory includes its resolved PixelSpec. Each numbered variant directory contains a layered `source.aseprite` and PNGs numbered in playback order. Reading and compositing the source must match the rendered frames pixel for pixel. Use a fresh output path. A failure in any group cancels the batch.
- **Read the report.** The `rows` in `report.json` match the preview from top to bottom. Each lists the theme, variant, source, canvas, layers, durations, tags, and frame checks. `off_palette` compares against the supplied PixelSpec and is empty during standalone verification. `outsideTheme` lists colors that violate project rules and their pixel counts. Semi-transparent or disallowed pixels fail validation. Isolated pixels are flagged for inspection.
- **Preview.** Each input occupies one row in the order supplied. Frames run left to right and align at the bottom center. The background tiles at native size. Use this to compare assets at a common pixel scale. Check engine-specific sorting, scaling, shaders, and lighting separately. Verify the anchors and offsets when positioning parts precisely.
- **Edit.** Frame numbers start at 1. Provide a single-layer PNG the size of the canvas and keep transparent areas clear. The editor replaces an existing cel on a uniquely named regular layer in an RGBA source. It rejects linked cels and the cels they reference. Write a new file, then run `verify` and `preview` again.
- **Check format support.** The native reader and writer handle ordinary sprites and common blend modes including Normal, Multiply, Screen, Darken, and Addition. Use Aseprite to export and compare complex group opacity, animated indexed palettes, special blends, or tilemap layers. State which visual checks you performed.
