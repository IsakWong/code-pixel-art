"""用同一组分层稿和摆放表绘制鲸跃港，比较八张按材质对齐的色盘。"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from pixelartkit.drawing import draw, output_directory, verify
from pixelartkit.project import Project, read_object, write_object

PALETTES = ("coral", "lagoon", "sakura", "neon", "arcade", "woodcut", "amber", "pocket")
CELL, COLUMNS = 32, 8


def render(project, name, folder):
    palette = project.root / "palettes" / f"{name}.gpl"
    sprites = {}
    for source in sorted(project.root.glob("*/*.pixelspec.json")):
        spec = read_object(source)
        dest = folder / spec["name"]
        result = draw(project, source, [], "base", dest, None, palette_file=palette)
        with Image.open((dest / result["sources"][0]).with_name("001.png")) as image:
            sprites[spec["name"]] = image.convert("RGBA"), spec["anchor_px"]
    return sprites, project.theme(None, palette)


def compose(sprites, size, items):
    # 横版以摆放表顺序决定遮挡，坐标是原寸图中的锚点位置。
    scene = Image.new("RGBA", tuple(size))
    for name, x, y in items:
        sprite, (u, v) = sprites[name]
        scene.alpha_composite(sprite, (x - u, y - v))
    if scene.getextrema()[3] != (255, 255):
        raise ValueError("场景底图没有铺满")
    return scene


def atlas(sprites, labels, cell=CELL, columns=COLUMNS):
    rows = (len(labels) + columns - 1) // columns
    sheet = Image.new("RGBA", (cell * columns, cell * rows))
    frames = {}
    for i, (name, label) in enumerate(labels.items()):
        image, anchor = sprites[name]
        if image.size != (cell, cell):
            raise ValueError(f"{name} 的画布与图集网格不符")
        x, y = i % columns * cell, i // columns * cell
        sheet.paste(image, (x, y))
        frames[name] = {"label": label, "rect": [x, y, cell, cell], "anchor_px": anchor}
    return sheet, frames


def enlarge(image, scale):
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def grid(images, columns, gap=4):
    w, h = images[0].size
    rows = (len(images) + columns - 1) // columns
    board = Image.new("RGB", (columns * (w + gap) - gap, rows * (h + gap) - gap), "#16182D")
    for i, image in enumerate(images):
        board.paste(image, (i % columns * (w + gap), i // columns * (h + gap)))
    return board


def caption(scene, name, colors):
    # 色条只列不同的颜色。限色盘允许多个材质色位合到同一色值。
    colors = list(dict.fromkeys(colors))
    w, h = scene.size
    card = Image.new("RGB", (w, h + 18), "#16182D")
    card.paste(scene)
    pen = ImageDraw.Draw(card)
    pen.fontmode = "1"
    pen.text((4, h + 3), f"{PALETTES.index(name) + 1:02}   {name.upper()}   /   {len(colors)}", fill="#F5EAD4")
    for i, color in enumerate(colors):
        x = w - 260 + i * 256 // len(colors)
        end = w - 260 + (i + 1) * 256 // len(colors)
        pen.rectangle((x, h + 6, end - 1, h + 11), fill=color)
    return card


def examples(output):
    project = Project(ROOT)
    layout = read_object(ROOT / "map.json")
    labels = read_object(ROOT / "objects.json")
    preview = output / "preview"
    cards, studies, samples = [], [], []
    for index, name in enumerate(PALETTES):
        print(name, flush=True)
        sprites, theme = render(project, name, output / "sources" / name)
        scene = compose(sprites, layout["canvas"], layout["scene"])
        sheet, frames = atlas(sprites, labels)
        dest = preview / name
        dest.mkdir(parents=True)
        for image, filename in [(scene, "scene.png"), (sheet, "objects.png")]:
            image.save(dest / filename)
            if not verify(dest / filename, theme)["ok"]:
                raise ValueError(f"{name}/{filename} 未通过色盘或透明度检查")
        cards.append(caption(scene, name, theme.master))
        if index == 0:
            write_object(preview / "atlas.json", {
                "images": {key: f"{key}/objects.png" for key in PALETTES},
                "size": list(sheet.size), "cell": [CELL, CELL], "origin": "top-left",
                "ppu": project.config["world"]["ppu"], "frames": frames,
            })
            enlarge(scene, project.scale).save(preview / "scene-x4.png")
            paper = Image.new("RGB", sheet.size, "#54627E")
            paper.paste(sheet, mask=sheet.getchannel("A"))
            enlarge(paper, project.scale).save(preview / "objects-x4.png")
        folder = output / "studies" / name
        folder.mkdir(parents=True)
        for i, (title, items) in enumerate(layout["studies"].items()):
            study = compose(sprites, layout["study_size"], items)
            study.save(folder / f"{title}.png")
            if i == index:
                studies.append(study)
        row = Image.new("RGB", (8 * CELL, CELL), "#54627E")
        for i, key in enumerate(("cat", "wheel", "lantern", "chest", "bottle", "flowers", "shell", "calf")):
            image, _ = sprites[key]
            row.paste(image, (i * CELL, 0), image.getchannel("A"))
        samples.append(row)
    enlarge(grid(cards[:4], 2), 2).save(preview / "full.png")
    enlarge(grid(cards[4:], 2), 2).save(preview / "limited.png")
    enlarge(grid(studies, 4), 2).save(preview / "studies.png")
    enlarge(grid(samples, 1, 1), 3).save(preview / "samples.png")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="新的输出目录")
    args = cli.parse_args()
    with output_directory(args.out) as output:
        examples(output)
    print(args.out)
