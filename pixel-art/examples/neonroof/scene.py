"""按同一份摆放表绘制夜猫街和天台黑猫，导出三套色盘原图与透明精灵图集。"""

import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from pixelartkit.drawing import draw, output_directory, read_frames, source_document, verify
from pixelartkit.project import Project, read_object, write_object

PALETTES = ("moon", "pulse", "dawn")
CELL, COLUMNS = 48, 6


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


def save_layers(path, image, items, sprites, theme, labels):
    # 一件物体占一层，保留被遮挡的像素和超出取景框的部分。
    colors = {c: bytes.fromhex(c[1:] + "FF") for c in theme.master}
    doc = source_document({"canvas": image.size, "layers": []}, {}, "base", None, [(0, 100)], [], colors)
    for i, (key, x, y) in enumerate(items, 1):
        sprite, (ax, ay) = sprites[key]
        cel = (x - ax, y - ay, *sprite.size, sprite.tobytes())
        doc.append_top_layer(f"{i:02} {labels.get(key, key)}", blend_mode=0, per_frame_cels=[cel])
    doc.save(path)
    frames, info = read_frames(path)
    if len(info["layers"]) != len(items) or frames[0].tobytes() != image.tobytes():
        raise ValueError(f"{path} 的分层合图与原图不一致")


def examples(output):
    project = Project(ROOT)
    layout = read_object(ROOT / "map.json")
    labels = read_object(ROOT / "objects.json")
    preview = output / "preview"
    cards = []
    for name in PALETTES:
        print(name, flush=True)
        sprites, theme = render(project, name, output / "sources" / name)
        street = compose(sprites, layout["canvas"], layout["scene"])
        roof = compose(sprites, layout["study_size"], layout["studies"]["天台黑猫"])
        sheet, frames = atlas(sprites, labels, CELL, COLUMNS)
        dest = preview / name
        dest.mkdir(parents=True)
        sources = output / "sources" / name
        save_layers(sources / "scene.aseprite", street, layout["scene"], sprites, theme, labels)
        save_layers(sources / "roof.aseprite", roof, layout["studies"]["天台黑猫"], sprites, theme, labels)
        for filename, image in [("scene", street), ("roof", roof), ("objects", sheet)]:
            path = dest / f"{filename}.png"
            image.save(path)
            if not verify(path, theme)["ok"]:
                raise ValueError(f"{path} 未通过色盘或透明度检查")
        cards.extend([street, roof])
        if name == PALETTES[0]:
            write_object(preview / "atlas.json", {
                "images": {key: f"{key}/objects.png" for key in PALETTES},
                "size": list(sheet.size), "cell": [CELL, CELL], "origin": "top-left",
                "ppu": project.config["world"]["ppu"], "frames": frames,
            })
            enlarge(street, project.scale).save(preview / "scene-x3.png")
            paper = Image.new("RGB", sheet.size, "#535578")
            paper.paste(sheet, mask=sheet.getchannel("A"))
            enlarge(paper, project.scale).save(preview / "objects-x3.png")
        if name == "dawn":
            enlarge(roof, project.scale).save(preview / "roof-dawn-x3.png")
    grid(cards, 2).save(preview / "compare.png")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="新的输出目录")
    args = cli.parse_args()
    with output_directory(args.out) as output:
        examples(output)
    print(args.out)
