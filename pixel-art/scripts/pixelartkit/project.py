"""读取项目、主题和材质。每次独立解析，无全局当前主题。"""

import json
import re
from pathlib import Path

from .colors import is_shade, quantize_value, rgb, shade_bases

ROLES = ("occlusion", "shadow", "base", "highlight")
SHADING = ("strict", "fixed-hs", "manual")


def read_object(path: Path) -> dict:
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(obj, dict):
        raise ValueError(f"{path} 必须是 JSON 对象")
    return obj


def write_object(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def name_id(name: str) -> str:
    if not isinstance(name, str) or not re.fullmatch(r"[\w-]+", name):
        raise ValueError(f"名称只允许文字、数字、下划线和连字符，收到 {name!r}")
    return name


def read_gpl(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0].strip() != "GIMP Palette":
        raise ValueError(f"{path} 缺少 GIMP Palette 文件头")
    colors = []
    for number, line in enumerate(lines[1:], 2):
        line = line.strip()
        if not line or line.startswith(("#", "Name:", "Columns:")):
            continue
        try:
            parts = line.split()[:3]
            if len(parts) != 3:
                raise ValueError
            colors.append("#" + bytes(map(int, parts)).hex().upper())
        except ValueError as error:
            raise ValueError(f"{path} 第 {number} 行 RGB 无效") from error
    if not colors:
        raise ValueError(f"{path} 没有色值")
    return colors


def positive(value: int) -> int:
    if type(value) is not int or value < 1:
        raise ValueError(f"需要正整数，收到 {value!r}")
    return value


def add_theme(root: Path, name: str) -> None:
    directory = root / "themes" / name_id(name)
    if directory.exists():
        raise FileExistsError(f"主题已存在，未覆盖 {directory}")
    directory.mkdir(parents=True)
    (directory / "materials").mkdir()
    (directory / "references").mkdir()
    write_object(directory / "theme.json", {"description": "", "lighting": ""})


def initialize(root: Path, themes: list[str], ppu: int, tile: list[int], perspective: str,
               shading: str, master: Path | None) -> dict:
    """首建时不覆盖已有目录。允许在空目录或尚未建立的目录中初始化。"""
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"{root} 非空，已有项目请用 add-theme 或引用现有色盘")
    if len({name_id(s).casefold() for s in themes}) != len(themes):
        raise ValueError("主题名称重复")
    world = {"ppu": positive(ppu), "tileSize": [positive(n) for n in tile],
             "perspective": perspective, "outline": "none", "filter": "nearest"}
    if master:
        read_gpl(master)
    for folder in ("palettes", "materials", "references", "drafts", "out"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    target = root / "palettes/world-master.gpl"
    if master:
        target.write_bytes(master.read_bytes())
    else:
        # 使用原创示例色阶，新项目可直接试画。自带母盘的项目不混入示例配色。
        rows = ["GIMP Palette", "Name: Starter", "Columns: 4", "#"]
        for material, base in (("wood", (144, 80, 48)), ("brass", (184, 144, 64)),
                               ("jade", (64, 144, 128)), ("slate", (64, 88, 136))):
            ramp = {}
            for role, factor in zip(ROLES, (2, 5, 8, 11)):
                color = bytes(c * factor // 8 for c in base)
                ramp[role] = "#" + color.hex().upper()
                rows.append(f"{color[0]:3} {color[1]:3} {color[2]:3}  {material}.{role}")
            write_object(root / "materials" / f"{material}.json", ramp)
        target.write_text("\n".join(rows) + "\n", encoding="utf-8")
    for theme in themes:
        add_theme(root, theme)
    config = {
        "version": 1, "world": world, "output": {"previewScale": 4},
        "palette": {"master": "palettes/world-master.gpl", "materials": "materials", "shading": shading},
    }
    write_object(root / "project.json", config)
    return {"project": str(root / "project.json"), "themes": themes, "world": world}


def material_files(directory: Path) -> dict:
    files = {}
    for path in sorted(directory.glob("*")):
        if path.suffix not in (".json", ".gpl"):
            continue
        # 与 GPL 同名且明确指向它的 JSON 是导出索引，颜色仍以 GPL 为准。
        if path.suffix == ".json" and path.with_suffix(".gpl").is_file():
            if read_object(path).get("file") == path.with_suffix(".gpl").name:
                continue
        key = name_id(path.stem.removeprefix("mat-"))
        if key in files:
            raise ValueError(f"{directory} 内材质 {key} 重名")
        files[key] = path
    return files


def read_material(path: Path, master: tuple[str, ...], shading: str) -> dict:
    if path.suffix == ".gpl":
        colors = read_gpl(path)
        if len(colors) < 4:
            raise ValueError(f"{path} 需要遮蔽、阴影、本色和受光四格")
        data = dict(zip(ROLES, colors))
        data.update({f"accent{i}": c for i, c in enumerate(colors[4:], 1)})
    else:
        data = read_object(path)
    if not set(ROLES).issubset(data):
        raise ValueError(f"{path} 缺少材质色阶 {', '.join(sorted(set(ROLES) - data.keys()))}")
    for slot, color in data.items():
        name_id(slot)
        if not isinstance(color, str) or not re.fullmatch("#[0-9a-fA-F]{6}", color):
            raise ValueError(f"{path} 的 {slot} 需要 #RRGGBB")
        data[slot] = color.upper()
    for slot, color in data.items():
        if slot == "base" or slot not in ROLES or shading == "strict":
            if color not in master:
                raise ValueError(f"{path} 的 {slot} {color} 未收录在母盘")
        elif shading == "fixed-hs" and not is_shade(rgb(data["base"]), rgb(color)):
            raise ValueError(f"{path} 的 {slot} 改变了本色的色相或饱和度")
    values = [max(rgb(data[k])) for k in ROLES]
    if any(a >= b for a, b in zip(values, values[1:])):
        raise ValueError(f"{path} 的四级明度需依次递增")
    return data


class Project:
    def __init__(self, root: Path):
        self.root = root
        self.config = read_object(root / "project.json")
        if self.config.get("version") != 1:
            raise ValueError("只支持 version 1 的项目配置")
        world = self.config["world"]
        positive(world["ppu"])
        w, h = world["tileSize"]
        positive(w)
        positive(h)
        self.scale = positive(self.config.get("output", {}).get("previewScale", 4))
        self.themes = sorted(name_id(p.parent.name) for p in (root / "themes").glob("*/theme.json"))

    def theme(self, name: str | None, replacement: Path | None = None):
        if name is None and len(self.themes) == 1:
            name = self.themes[0]
        if name not in self.themes:
            raise ValueError(f"请指定有效主题 --theme，可选 {', '.join(self.themes)}")
        return Theme(self, name, replacement)


class Theme:
    def __init__(self, project: Project, name: str, replacement: Path | None = None):
        self.name = name
        root = project.root
        directory = root / "themes" / name
        self.settings = read_object(directory / "theme.json")
        if "world" in self.settings:
            raise ValueError(f"{name} 的世界尺度须在 project.json 定义")
        palette = project.config["palette"] | self.settings.get("palette", {})
        self.shading = palette["shading"]
        if self.shading not in SHADING:
            raise ValueError(f"未知明暗规则 {self.shading}")
        self.master = tuple(read_gpl(root / palette["master"]))
        files = material_files(root / palette["materials"]) | material_files(directory / "materials")
        self.materials = {key: read_material(path, self.master, self.shading) for key, path in files.items()}
        self.slots = {}
        if replacement:
            target = tuple(read_gpl(replacement))
            if len(target) != len(self.master):
                raise ValueError(f"换色盘需要与主题 {name} 的母盘等长，预期 {len(self.master)} 色，实际 {len(target)} 色")
            for old, new in zip(self.master, target):
                if self.slots.setdefault(old, new) != new:
                    raise ValueError(f"母盘重复色 {old} 在换色盘有多个目标色，请先对齐色位")
            self.master = target
        self.allowed = set(self.master)
        if not self.slots:
            for ramp in self.materials.values():
                self.allowed.update(ramp.values())

    def accepts(self, color: str) -> bool:
        return color in self.allowed or (self.shading == "fixed-hs" and bool(shade_bases(rgb(color), self.master)))

    def swapped_color(self, color: str, base: str | None = None) -> str:
        if not self.slots:
            return color
        if color in self.slots:
            return self.slots[color]
        # 非母盘色只有明确的材质来源才能随主色重算。不要猜测同色像素属于哪一种材质。
        if base and self.shading == "fixed-hs" and base in self.slots:
            target = rgb(self.slots[base])
            value = min(255, round(max(rgb(color)) * max(target) / max(rgb(base))))
            return "#" + bytes(quantize_value(target, (value,) * 3)).hex().upper()
        raise ValueError(f"{color} 没有对应母盘色位，请为派生色标注 @材质.色阶 或使用主题材质覆盖")

    def resolve(self, source: dict, materials: dict | None = None) -> dict:
        swaps = materials or {}
        if unknown := (swaps.keys() | set(swaps.values())) - self.materials.keys():
            raise ValueError(f"主题 {self.name} 缺少材质 {', '.join(sorted(unknown))}")
        used = set()

        def resolve_color(value):
            if not isinstance(value, str) or not value.startswith("@"):
                if not self.slots:
                    return value
                from .codeart import core
                r, g, b, alpha = core.hex_to_rgba(value)
                if not alpha:
                    return value
                return self.swapped_color(f"#{r:02X}{g:02X}{b:02X}") + (f"{alpha:02X}" if alpha != 255 else "")
            material, _, role = value[1:].partition(".")
            used.add(material)
            target = swaps.get(material, material)
            try:
                ramp = self.materials[target]
                return self.swapped_color(ramp[role], ramp["base"] if role in ROLES else None)
            except KeyError as error:
                raise ValueError(f"主题 {self.name} 缺少 @{target}.{role}") from error

        def palette(mapping):
            if not isinstance(mapping, dict):
                raise ValueError("PixelSpec 色盘必须是字符到颜色或材质引用的映射")
            return {key: resolve_color(value) for key, value in mapping.items()}

        spec = dict(source)
        spec.pop("theme", None)
        spec["palette"] = palette(spec["palette"])
        if "variants" in spec:
            spec["variants"] = {key: palette(colors) for key, colors in spec["variants"].items()}
        if unused := swaps.keys() - used:
            raise ValueError(f"稿件未引用这些材质 {', '.join(sorted(unused))}，请先标注 @材质.色阶")
        return spec
