"""从蓝藻钟乳洞的 PixelSpec 生成分层精灵、原色场景和独立的水面遮罩。"""

import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from pixelartkit.drawing import draw, output_directory, verify
from pixelartkit.project import Project, read_object


def render(work):
    project = Project(ROOT)
    layout = read_object(ROOT / "map.json")
    sprites = {}
    for path in sorted(ROOT.glob("*/*.pixelspec.json")):
        spec = read_object(path)
        name = spec["name"]
        dest = work / name
        result = draw(project, path, ["cavern"], "base", dest, None)
        with Image.open((dest / result["sources"][0]).with_name("001.png")) as image:
            sprites[name] = image.convert("RGBA"), spec["anchor_px"]

    scene = Image.new("RGBA", layout["canvas"])
    water = Image.new("L", scene.size)
    for name, x, y in layout["scene"]:
        art, (ax, ay) = sprites[name]
        origin = (x - ax, y - ay)
        scene.alpha_composite(art, origin)
        # 只保留最后可见的水面，倒影不会淹没桥墩、浮标和前景。
        alpha = art.getchannel("A")
        water.paste(255 if name == "pool" else 0, origin, alpha)
    if scene.getextrema()[3] != (255, 255) or not water.getbbox() or water.getbbox()[1] != layout["water_y"]:
        raise ValueError("请检查场景铺满情况和水线位置")
    return scene, water, sprites, layout


def examples(folder):
    project = Project(ROOT)
    scene, water, sprites, layout = render(folder / "sources")
    sheet = Image.new("RGBA", (72 * 5, 88 * ((len(layout["labels"]) + 4) // 5)), "#0A4050")
    for i, key in enumerate(layout["labels"]):
        art = sprites[key][0]
        sheet.alpha_composite(art, (i % 5 * 72 + (72 - art.width) // 2, i // 5 * 88 + (88 - art.height) // 2))
    for name, image in (("scene", scene), ("objects", sheet)):
        dest = folder / f"{name}.png"
        image.save(dest)
        if not verify(dest, project.theme("cavern"))["ok"]:
            raise ValueError(f"{name} 未通过色盘检查")
        image.resize((image.width * project.scale, image.height * project.scale),
                     Image.Resampling.NEAREST).save(folder / f"{name}-x{project.scale}.png")
    water.save(folder / "water.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="新的输出目录")
    args = parser.parse_args()
    with output_directory(args.out) as output:
        examples(output)
    print(args.out)
