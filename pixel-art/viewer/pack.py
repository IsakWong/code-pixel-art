"""将各个示例的 PixelSpec、布局与色盘打包成离线预览数据。"""

import argparse
import base64
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
ROOT = SKILL / "examples/woodland"
sys.path.insert(0, str(SKILL / "examples"))
from woodland.scene import compose, render_assets
from whaleport import scene as port
from neonroof import scene as city
from grotto import scene as grotto
from seedshop import scene as shop
from pixelartkit.project import Project, read_gpl, read_object


def png(image):
    data = io.BytesIO()
    image.save(data, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(data.getvalue()).decode("ascii")


def pack(work):
    sprites = render_assets(work)
    world = Project(ROOT)
    layout = read_object(ROOT / "map.json")
    theme = world.theme("forest")
    ground = compose(sprites, layout, ground_only=True)
    data = {"ppu": world.config["world"]["ppu"], "tile": world.config["world"]["tileSize"],
            "ground": png(ground), "layout": layout["objects"], "sprites": {}, "palettes": {}}
    for name, (image, spec) in sprites.items():
        if name in ("shade", "contact"):
            continue
        sprite = {"src": png(image), "anchor": spec["anchor_px"]}
        if any(c.startswith("@leaves.") for c in spec["palette"].values()):
            sprite["maple"] = True
        data["sprites"][name] = sprite

    for key in ("day", "night"):
        data["palettes"][key] = {"colors": read_gpl(ROOT / f"palettes/{key}.gpl")}
    data["palettes"]["maple"] = {"colors": list(theme.master)}
    for role, col in theme.materials["leaves"].items():
        data["palettes"]["maple"]["colors"][theme.master.index(col)] = theme.materials["maple"][role]
    for path in sorted((SKILL / "palettes").glob("*/*.gpl")):
        meta = path.read_text(encoding="utf-8").splitlines()
        colors = read_gpl(path)
        info = {"name": meta[1].removeprefix("Name: ").strip(), "group": path.parent.name, "colors": colors}
        mapped = ROOT / "palettes" / path.name
        if mapped.exists():
            info["slots"] = read_gpl(mapped)
            if len(info["slots"]) != len(theme.master) or set(info["slots"]) - set(colors):
                raise ValueError(f"{mapped} 色位数或原盘色值不符")
        data["palettes"][path.stem] = info
    return data


def pack_side(work, demo, title, ground, rect):
    project = Project(demo.ROOT)
    layout = read_object(demo.ROOT / "map.json")
    sprites, theme = port.render(project, demo.PALETTES[0], work)
    atlas, frames = port.atlas(sprites, read_object(demo.ROOT / "objects.json"), demo.CELL, demo.COLUMNS)
    # 横版按摆放表确定遮挡关系。浏览器按各自的母盘色位换色。
    views = {
        "scene": {"label": title, "src": png(port.compose(sprites, layout["canvas"], layout["scene"]))},
        "atlas": {"label": "物体图集", "src": png(atlas)},
    }
    for i, (title, items) in enumerate(layout["studies"].items(), 1):
        views[f"study-{i}"] = {"label": title, "src": png(port.compose(sprites, layout["study_size"], items))}
    if "roofPrompt" in layout:
        views["study-1"]["prompt"] = layout["roofPrompt"]
    palettes = {}
    for key in demo.PALETTES:
        slots = read_gpl(demo.ROOT / f"palettes/{key}.gpl")
        if len(slots) != len(theme.master):
            raise ValueError(f"{title} {key} 与母盘色位数不符")
        palettes[key] = {"colors": list(dict.fromkeys(slots)), "slots": slots}
    return {"ppu": project.config["world"]["ppu"], "tile": project.config["world"]["tileSize"],
            "views": views, "frames": frames, "cell": demo.CELL, "palettes": palettes,
            "prompt": layout["prompt"], "ground": png(sprites[ground][0].crop(rect))}


def pack_grotto(work):
    project = Project(grotto.ROOT)
    theme = project.theme("cavern")
    scene, water, sprites, layout = grotto.render(work)
    # 用母盘中的灯芯色标记发光源。换色后仍沿用原始标记，避免误亮同色岩壁。
    sources = {key: [theme.materials[key][slot] for slot in ("accent1", "accent2")]
               for key in ("algae", "brass")}
    return {
        "ppu": project.config["world"]["ppu"], "tile": project.config["world"]["tileSize"],
        "views": {"scene": {"src": png(scene)}},
        "water": png(water), "waterY": layout["water_y"], "sources": sources,
        "sprites": {name: {"src": png(sprites[name][0]), "anchor": sprites[name][1]}
                    for name in layout["labels"]},
        "names": {"scene": "蓝藻钟乳洞", **layout["labels"]},
        "palettes": {"grotto": {"colors": list(theme.master)}},
    }


def pack_seedshop(work):
    project = Project(shop.ROOT)
    scene, floor, sprites, layout, planes, aperture = shop.render(work)
    atlas, frames = shop.atlas(sprites, layout)
    x, y = layout["origin"]
    return {
        "ppu": project.config["world"]["ppu"], "tile": project.config["world"]["tileSize"],
        "views": {"scene": {"label": "屋顶种子铺", "src": png(scene)},
                  "atlas": {"label": "物件与瓦片", "src": png(atlas)}},
        "frames": frames, "origin": layout["origin"], "grid": [len(layout["floor"][0]), len(layout["floor"])],
        "ground": png(floor.crop((x-32, y+80, x+32, y+112))),
        "receivers": png(planes), "windowMask": png(aperture),
        "feet": layout["feet"], "tops": layout["tops"],
        "casters": [item for item in layout["scene"] if item[0] in layout["feet"]],
        "palettes": {"pear36": {"colors": list(project.theme("solarium").master)}},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, help="临时目录的父目录")
    args = parser.parse_args()
    if args.work:
        args.work.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        forest = pack(Path(folder) / "woodland")
        harbor = pack_side(Path(folder) / "whaleport", port, "鲸跃港", "sand", (16, 18, 144, 34))
        street = pack_side(Path(folder) / "neonroof", city, "夜猫街", "roof-deck", (310, 15, 436, 31))
        cave = pack_grotto(Path(folder) / "grotto")
        greenhouse = pack_seedshop(Path(folder) / "seedshop")
    for name, data in (("woodland", forest), ("whaleport", harbor), ("grotto", cave), ("neonroof", street),
                       ("seedshop", greenhouse)):
        text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        (HERE / f"{name}.js").write_text(f"// 由 pack.py 生成\nconst {name.upper()} = {text};\n",
                                         encoding="utf-8", newline="\n")
    print(f"林溪小屋 {len(forest['sprites'])} 份素材，鲸跃港 {len(harbor['views'])} 张整图、"
          f"{len(harbor['frames'])} 件精灵和 {len(harbor['palettes'])} 套场景色盘，"
          f"蓝藻钟乳洞 {len(cave['sprites'])} 份素材，"
          f"屋顶种子铺 {len(greenhouse['frames'])} 份素材，"
          f"夜猫街 {len(street['views'])} 张整图、{len(street['frames'])} 件精灵和 {len(street['palettes'])} 套场景色盘")
