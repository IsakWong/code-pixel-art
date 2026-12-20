"""把独立 PixelSpec 拼成一张可改布局的林间小地图。"""

import argparse
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from pixelartkit.drawing import draw, output_directory, verify
from pixelartkit.project import Project, read_object

# 道路和水面各一张 4×4 过渡图集。按左上、右上、右下、左下四角取位。
CORNERS = ((0, 0), (1, 0), (1, 1), (0, 1))


def compose(sprites, layout, *, ground_only=False):
    grid = layout["ground"]
    cols, rows = len(grid[0]) - 1, len(grid) - 1
    if any(len(row) != cols + 1 or set(row) - set(".+~") for row in grid):
        raise ValueError("地图各行须等长，只支持 . 草地、+ 小路和 ~ 水面")
    result = Image.new("RGBA", (cols * 16, rows * 16))
    terrain = Image.new("L", result.size)
    rng = random.Random(17)
    anchors = {name: spec["anchor_px"] for name, (_, spec) in sprites.items()}

    def place(name, x, y):
        u, v = anchors[name]
        result.alpha_composite(sprites[name][0], (x - u, y - v))

    def tile(name, index, x, y):
        u, v = (index % 4) * 16, (index // 4) * 16
        piece = sprites[name][0].crop((u, v, u + 16, v + 16))
        result.alpha_composite(piece, (16 * x, 16 * y))
        if name != "meadow":
            terrain.paste(255, (16 * x, 16 * y), piece.getchannel("A"))

    for y in range(rows):
        for x in range(cols):
            tile("meadow", rng.randrange(4), x, y)
            corners = [grid[y + dy][x + dx] for dx, dy in CORNERS]
            for key, name in (("+", "trail"), ("~", "stream")):
                index = sum(1 << i for i, symbol in enumerate(corners) if symbol == key)
                if index:
                    tile(name, index, x, y)

    for y in range(rows):
        for x in range(cols):
            if all(grid[y + dy][x + dx] == "." for dx, dy in CORNERS) and rng.random() < 0.6:
                place("grass", x * 16 + rng.randrange(16), y * 16 + rng.randrange(16))
    if ground_only:
        # 交互预览独立计算投影和接触遮蔽，底图不烘入这两层。
        return result
    items = [(name, x, y) for name, locations in layout["objects"].items() for x, y in locations]
    ground = result.copy()
    for name, x, y in items:
        if name in ("oak", "pine", "hazel", "cherry"):
            place("shade", x, y)
        elif name in ("stump", "boulder", "shrub", "sign"):
            place("contact", x, y)
        elif name == "cottage":
            place("shade", x - 17, y - 3)
            place("shade", x + 17, y - 3)
    # 树影只落在草地。用瓦片的覆盖范围判断，避免换色时误判同色的水面。
    result.paste(ground, mask=terrain)
    for item in sorted(items, key=lambda entry: entry[2]):
        place(*item)
    return result


def render_assets(folder, palette=None, materials=None):
    project = Project(ROOT)
    sprites = {}
    for source in sorted(ROOT.glob("*/*.pixelspec.json")):
        spec = read_object(source)
        name = spec["name"]
        used = {value.split(".")[0][1:] for value in spec["palette"].values() if value.startswith("@")}
        swaps = {k: v for k, v in (materials or {}).items() if k in used}
        dest = folder / name
        draw(project, source, ["forest"], "base", dest, None, palette_file=palette, materials=swaps)
        with Image.open(dest / "forest/01/001.png") as image:
            sprites[name] = image.convert("RGBA"), spec
    return sprites


def render(folder, palette=None, materials=None):
    project = Project(ROOT)
    sprites = render_assets(folder, palette, materials)
    result = compose(sprites, read_object(ROOT / "map.json"))
    if result.getextrema()[3] != (255, 255):
        raise ValueError("场景有未铺满的像素")
    result.save(folder / "scene.png")
    if not verify(folder / "scene.png", project.theme("forest", palette))["ok"]:
        raise ValueError("场景未通过主题检查")
    result.resize((result.width * project.scale, result.height * project.scale),
                  Image.Resampling.NEAREST).save(folder / f"scene-x{project.scale}.png")
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="新的输出目录")
    args = cli.parse_args()
    with output_directory(args.out) as output:
        render(output / "day")
        night = render(output / "night", palette=ROOT / "palettes/night.gpl")
        maple = render(output / "maple", materials={"leaves": "maple"})
        pair = Image.new("RGB", (night.width * 2 + 4, night.height), "#101933")
        pair.paste(night)
        pair.paste(maple, (night.width + 4, 0))
        pair.resize((pair.width * 2, pair.height * 2), Image.Resampling.NEAREST).save(output / "swaps.png")
    print(args.out)
