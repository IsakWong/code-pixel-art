"""按 2:1 菱形网格拼装屋顶种子铺，保留每件物品的原寸图层和落点。"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from pixelartkit.drawing import draw, output_directory, read_frames, source_document, verify
from pixelartkit.project import Project, read_object


def render(work):
    project = Project(ROOT)
    layout = read_object(ROOT / "map.json")
    sprites = {}
    for path in sorted(ROOT.glob("*/*.pixelspec.json")):
        spec = read_object(path)
        key = spec["name"]
        dest = work / key
        result = draw(project, path, ["solarium"], "base", dest, None)
        with Image.open((dest / result["sources"][0]).with_name("001.png")) as image:
            sprites[key] = image.convert("RGBA"), spec["anchor_px"]

    scene = Image.new("RGBA", layout["canvas"])
    floor = Image.new("RGBA", scene.size)
    ox, oy = layout["origin"]
    step = project.config["world"]["tileSize"][0] // 2
    for j, row in enumerate(layout["floor"]):
        for i, variant in enumerate(row):
            art, (ax, ay) = sprites[f"planks{variant}"]
            floor.alpha_composite(art, (ox + (i-j)*step - ax, oy + (i+j+1)*step//2 - ay))
    if floor.getchannel("A").histogram()[255] != sum(map(len, layout["floor"])) * step**2:
        raise ValueError("请检查木地板的接缝与重叠")

    sprites["floor"] = floor, layout["origin"]
    theme = project.theme("solarium")
    colors = {c: bytes.fromhex(c[1:] + "FF") for c in theme.master}
    doc = source_document({"canvas": scene.size, "layers": []}, {}, "base", None, [(0, 100)], [], colors)
    labels = {"floor": "杉木地板", "skyline": "城市天际线", "window": "温室窗", "wall": "砖墙",
              "eaves": "瓦檐", **layout["labels"]}

    # 0 表示不接收光影，其他值是可见表面高度加 1。每叠一层重新裁掉被挡住的区域。
    planes = Image.new("L", scene.size)
    aperture = Image.new("L", scene.size)
    for index, (key, u, v, z) in enumerate(layout["scene"], 1):
        art, (ax, ay) = sprites[key]
        pos = (ox + u-v - ax, oy + (u+v)//2 - z - ay)
        scene.alpha_composite(art, pos)
        cel = (*pos, *art.size, art.tobytes())
        doc.append_top_layer(f"{index:02} {labels[key]}", blend_mode=0, per_frame_cels=[cel])
        if key == "floor":
            planes.paste(1, pos, art.getchannel("A"))
            continue
        if key in ("mat", "petals"):
            continue
        alpha = art.getchannel("A")
        if key == "window":
            # 从窗户原稿读取天空色位。后续换色不改变拱窗、窗棂与吊篮的透光区域。
            sky = theme.materials["sky"]
            pixels = np.asarray(art)[:, :, :3]
            glass = np.zeros(pixels.shape[:2], dtype=np.uint8)
            for color in sky.values():
                glass[(pixels == list(bytes.fromhex(color[1:]))).all(axis=2)] = 255
            aperture.paste(Image.fromarray(glass), pos)
        elif key in ("basket", "garland", "wall"):
            aperture.paste(0, pos, alpha)
        heights = np.zeros((art.height, art.width), dtype=np.uint8)
        for x, y, w, h, level in layout["tops"].get(key, []):
            a, b = np.mgrid[x:x+w, y:y+h]
            heights[ay + (a+b)//2 - level, ax + a-b] = z + level + 1
        planes.paste(Image.fromarray(heights), pos, alpha)
    dest = work / "scene.aseprite"
    doc.save(dest)
    frames, info = read_frames(dest)
    if len(info["layers"]) != len(layout["scene"]) or frames[0].tobytes() != scene.tobytes():
        raise ValueError("整景分层源稿与逐件合图不一致")
    return scene, floor, sprites, layout, planes, aperture


def atlas(sprites, layout):
    sheet = Image.new("RGBA", layout["sheet"])
    frames = {}
    for key, (x, y) in layout["atlas"].items():
        art, anchor = sprites[key]
        x, y = x - art.width//2, y - art.height//2
        sheet.alpha_composite(art, (x, y))
        frames[key] = {"label": layout["labels"][key], "rect": [x, y, *art.size], "anchor_px": anchor}
    for key, frame in frames.items():
        x, y, w, h = frame["rect"]
        if sheet.crop((x, y, x+w, y+h)).tobytes() != sprites[key][0].tobytes():
            raise ValueError(f"{key} 图集切片不完整")
    return sheet, frames


def examples(folder):
    project = Project(ROOT)
    theme = project.theme("solarium")
    scene, _, sprites, layout, planes, aperture = render(folder / "sources")
    sheet, frames = atlas(sprites, layout)
    planes.save(folder / "receivers.png")
    aperture.save(folder / "window-mask.png")
    (folder / "atlas.json").write_text(json.dumps(frames, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for name, image in (("scene", scene), ("objects", sheet)):
        dest = folder / f"{name}.png"
        image.save(dest)
        if not verify(dest, theme)["ok"]:
            raise ValueError(f"{name} 未通过色盘检查")
        if name == "objects":
            background = theme.materials["sky"]["occlusion"]
            image = Image.alpha_composite(Image.new("RGBA", sheet.size, background), sheet)
        image.resize((image.width * project.scale, image.height * project.scale),
                     Image.Resampling.NEAREST).save(folder / f"{name}-x{project.scale}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="新的输出目录")
    args = parser.parse_args()
    with output_directory(args.out) as output:
        examples(output)
    print(args.out)
