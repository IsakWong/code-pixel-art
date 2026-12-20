"""按同一份摆放表绘制夜猫街和天台黑猫，导出三套色盘原图与透明精灵图集。"""

import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from whaleport.scene import atlas, compose, enlarge, grid, render
from pixelartkit.drawing import output_directory, read_frames, source_document, verify
from pixelartkit.project import Project, read_object, write_object

PALETTES = ("moon", "pulse", "dawn")
CELL, COLUMNS = 48, 6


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
