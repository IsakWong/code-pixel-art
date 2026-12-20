"""PixelSpec 只负责像素几何，主题、分层源稿与质量检查由本模块衔接。"""

import struct
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from PIL import Image

from .asefile import (ASE_MAGIC, CEL_TYPE_LINKED, CHUNK_CEL, CHUNK_PALETTE, CHUNK_SLICE,
                      CHUNK_TAGS, AseChunk, AseDocument, AseFrame, _encode_ase_string,
                      build_compressed_cel_chunk)
from .codeart import core, forge_core, ps
from .project import Project, Theme, write_object


def timeline(spec: dict) -> tuple[list, list]:
    """按 Clip 展开重复姿势，不合并视觉相同但时长不同的帧。"""
    frames = spec.get("frames") or [{}]
    names = {f["name"]: i for i, f in enumerate(frames) if "name" in f}
    order, tags = [], []
    for title, clip in spec.get("clips", {}).items():
        start = len(order)
        if "duration_ms" in clip and "ticks" in clip:
            raise ValueError(f"{title} 不能同时指定 duration_ms 和 ticks")
        durations = clip.get("duration_ms", clip.get("ticks", 100))
        for i, frame in enumerate(clip["frames"]):
            value = durations[i] if isinstance(durations, list) else durations
            if "ticks" in clip:
                value = round(1000 * value / clip.get("tick_hz", 60))
            if not 1 <= value <= 65535:
                raise ValueError(f"{title} 的帧时长超出 1 至 65535 毫秒")
            order.append((names.get(frame, frame), value))
        policy = clip.get("loop_policy", "cycle" if clip.get("loop", True) else "oneshot")
        tags.append((title, start, len(order) - 1, policy))
    used = {index for index, _ in order}
    order.extend((i, 100) for i in range(len(frames)) if i not in used)
    return order, tags


def source_document(spec: dict, plan: dict, label: str, variant: str | None, order: list, tags: list, colors: dict):
    width, height = spec["canvas"]
    header = bytearray(128)
    struct.pack_into("<HHHHHIH", header, 4, ASE_MAGIC, len(order), width, height, 32, 1, order[0][1])
    header[34:36] = b"\x01\x01"
    doc = AseDocument(header, [AseFrame(duration) for _, duration in order])
    first = doc.frames[0].chunks
    # RGBA 稿也保留这一变体实际声明的色板，供后续手绘取色。
    swatches = list(dict.fromkeys(colors.values()))
    payload = struct.pack("<III8x", len(swatches), 0, len(swatches) - 1)
    first.append(AseChunk(CHUNK_PALETTE, payload + b"".join(struct.pack("<H4B", 0, *c) for c in swatches)))
    if tags:
        payload = struct.pack("<H8x", len(tags))
        for title, start, end, policy in tags:
            payload += struct.pack("<HHBH10x", start, end, 2 if policy == "pingpong" else 0,
                                   1 if policy == "oneshot" else 0) + _encode_ase_string(title)
        first.append(AseChunk(CHUNK_TAGS, payload))
    if "anchor_px" in spec:
        x, y = spec["anchor_px"]
        if int(x) != x or int(y) != y:
            raise ValueError("Aseprite 锚点需使用整数像素坐标")
        payload = struct.pack("<III", 1, 2, 0) + _encode_ase_string("anchor")
        first.append(AseChunk(CHUNK_SLICE, payload + struct.pack("<IiiIIii", 0, 0, 0, width, height, int(x), int(y))))

    # 按图层单独渲染，保留被前景挡住的像素。全局轮廓只在合图后生成一次。
    for layer in sorted(spec["layers"], key=lambda entry: entry.get("z", 0)):
        name = layer["name"]
        isolated = dict(spec, layers=[layer], outline={"mode": "none"})
        cels = []
        for frame in plan["frames"]:
            current = frame["ref"] or {}
            local = dict(current, layers={name: current.get("layers", {}).get(name, {})})
            pixels = core.render_pixelspec(isolated, local, variant)
            cels.append((0, 0, width, height, pixels.tobytes()) if pixels.any() else None)
        doc.append_top_layer(name, blend_mode=0, per_frame_cels=[cels[i] for i, _ in order])
    if spec.get("outline", {}).get("mode", "none") != "none":
        cels = []
        for i, _ in order:
            pixels = plan["pixels"][label, i].copy()
            body = core.render_pixelspec(dict(spec, outline={"mode": "none"}), plan["frames"][i]["ref"], variant)
            pixels[body[..., 3] != 0] = 0
            cels.append((0, 0, width, height, pixels.tobytes()))
        doc.append_top_layer("Outline", blend_mode=0, per_frame_cels=cels)
    return doc


def read_frames(path: Path) -> tuple[list, dict]:
    if path.suffix.lower() == ".png":
        with Image.open(path) as image:
            return [image.convert("RGBA")], {"size": list(image.size)}
    doc = AseDocument.load(path)
    layers = doc.layers()
    if any(layer.layer_type == 2 or layer.blend_mode not in (0, 1, 2, 4, 16) for layer in layers):
        raise ValueError("含瓦片层或当前不支持的混合模式，请用 Aseprite 导出 PNG 后复核")
    size = (doc.width, doc.height)
    cache = doc._collect_frame_cels()
    if not doc.frames:
        raise ValueError(f"{path} 不含任何帧")
    frames = [Image.frombytes("RGBA", size, bytes(doc.composite_frame(i, cels_cache=cache)))
              for i in range(len(doc.frames))]
    info = {"size": list(size), "layers": [layer.name for layer in layers],
            "durations": [f.duration_ms for f in doc.frames], "tags": doc.frame_tags(),
            "slices": doc.slice_headers()}
    return frames, info


def replace_cel(path: Path, layer: str, frame: int, image: Path, output: Path) -> dict:
    """只替换一个现有普通图层的图像，拒绝会连带改变其他帧的操作。"""
    doc = AseDocument.load(path)
    targets = [item for item in doc.layers() if item.name == layer and item.layer_type == 0]
    if len(targets) != 1 or doc.color_depth != 32 or not 1 <= frame <= len(doc.frames):
        raise ValueError("需要 RGBA 源稿、唯一普通图层名和有效帧号（从 1 开始）")
    index = targets[0].index
    cels = doc._collect_frame_cels()
    if any(index in row and row[index].linked_frame == frame - 1 for row in cels):
        raise ValueError("其他帧链接了该图块，请先在 Aseprite 中解除链接")
    cel = cels[frame - 1].get(index)
    if cel is None or cel.cel_type == CEL_TYPE_LINKED:
        raise ValueError("指定图块为空或为链接图块，未写入")
    with Image.open(image) as source:
        if source.size != (doc.width, doc.height):
            raise ValueError("替换图像必须与源稿画布同尺寸")
        new = build_compressed_cel_chunk(index, 0, 0, *source.size, source.convert("RGBA").tobytes(),
                                         opacity=cel.opacity, z_index=cel.z_index)
    chunks = doc.frames[frame - 1].chunks
    pos = next(i for i, c in enumerate(chunks)
               if c.chunk_type == CHUNK_CEL and struct.unpack_from("<H", c.payload)[0] == index)
    chunks[pos] = new
    with output.open("xb") as target:
        target.write(doc.to_bytes())
    return {"output": str(output), "frame": frame, "layer": layer}


def inspect_pixels(image: Image.Image, theme: Theme, colors=None, outline=None) -> dict:
    metrics = core.qa_pixels(np.asarray(image), colors, outline)
    outside = {}
    for count, (r, g, b, alpha) in image.getcolors(image.width * image.height):
        color = f"#{r:02X}{g:02X}{b:02X}"
        if alpha and not theme.accepts(color):
            outside[color] = outside.get(color, 0) + count
    metrics["outsideTheme"] = outside
    metrics["ok"] = not outside and all((metrics[key] or 0) <= limit for key, limit in core.QA_PIXEL_GATES)
    return metrics


def verify(path: Path, theme: Theme) -> dict:
    frames, info = read_frames(path)
    reports = [inspect_pixels(image, theme) for image in frames]
    return {**info, "theme": theme.name, "frames": reports,
            "ok": any(r["visible"] for r in reports) and all(r["ok"] for r in reports)}


def sheet(rows: list, folder: Path, scale: int, background: Path | None):
    """主题或资产分行，帧分列。底边对齐，保持原生像素比例。"""
    width = max(row[0].width for row in rows)
    height = max(row[0].height for row in rows)
    size = (width * max(map(len, rows)), height * len(rows))
    if size[0] * size[1] * scale ** 2 > ps.MAX_IMAGE_PIXELS:
        raise ValueError("预览过大，请降低 previewScale 或拆分批次")
    result = Image.new("RGBA", size)
    if background:
        with Image.open(background) as source:
            tile = source.convert("RGBA")
        for y in range(0, result.height, tile.height):
            for x in range(0, result.width, tile.width):
                result.alpha_composite(tile, (x, y))
    for y, frames in enumerate(rows):
        for x, frame in enumerate(frames):
            result.alpha_composite(frame, (x * width + (width - frame.width) // 2, (y + 1) * height - frame.height))
    result.save(folder / "preview-x1.png")
    if scale != 1:
        result.resize((result.width * scale, result.height * scale), Image.Resampling.NEAREST).save(
            folder / f"preview-x{scale}.png")


@contextmanager
def output_directory(output: Path):
    """仅在 Windows 暂时占用目录时重试最后的重命名，不覆盖已有结果。"""
    output = output.absolute()
    if output.exists():
        raise FileExistsError(f"输出目录已存在，未覆盖 {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        folder = Path(temp) / "result"
        folder.mkdir()
        yield folder
        for attempt in range(4):
            try:
                forge_core.publish_directory_no_replace(folder, output)
                return
            except PermissionError as error:
                if attempt == 3 or getattr(error, "winerror", None) not in (5, 32):
                    raise
                time.sleep(0.05 * (2 ** attempt))


def draw(project: Project, source: Path, themes: list, variants: str, output: Path, background: Path | None,
         *, palette_file: Path | None = None, materials: dict | None = None) -> dict:
    original, _ = ps.load_spec(source)
    results, rows = [], []
    with output_directory(output) as folder:
        for selected in themes or [original.get("theme")]:
            theme = project.theme(selected, palette_file)
            spec = theme.resolve(original, materials)
            ps.validate_spec(spec)
            order, tags = timeline(spec)
            width, height = spec["canvas"]
            if max(width, height, len(order)) > 65535 or width * height * len(order) > ps.MAX_IMAGE_PIXELS:
                raise ValueError("超出源稿尺寸或帧数限制")
            choices = ps.select_variants(spec, variants)
            palette = core.parse_palette({"colors": spec["palette"], "variants": spec.get("variants", {})})
            target = folder / theme.name
            target.mkdir()
            write_object(target / "resolved.pixelspec.json", spec)
            for number, (label, variant) in enumerate(choices, 1):
                plan = ps.frame_plan(spec, [(label, variant)])
                colors = palette.resolve(variant)
                outline = ps._outline_colours(spec, colors)
                # 数字序号用作文件名，原始变体名仅留在清单中。
                dest = target / f"{number:02d}"
                dest.mkdir()
                doc = source_document(spec, plan, label, variant, order, tags, colors)
                path = dest / "source.aseprite"
                doc.save(path)
                frames, info = read_frames(path)
                reports = []
                for n, (image, (index, _)) in enumerate(zip(frames, order), 1):
                    if image.tobytes() != plan["pixels"][label, index].tobytes():
                        raise ValueError(f"{theme.name}/{label} 第 {n} 帧合图与 PixelSpec 不一致，请检查擦除色")
                    metrics = inspect_pixels(image, theme, list(colors.values()), outline)
                    if not metrics["ok"]:
                        raise ValueError(f"{theme.name}/{label} 第 {n} 帧未通过检查 {metrics}")
                    image.save(dest / f"{n:03d}.png")
                    reports.append(metrics)
                rows.append(frames)
                results.append({"theme": theme.name, "variant": label, "file": path.relative_to(folder).as_posix(),
                                **info, "frames": reports})
        sheet(rows, folder, project.scale, background)
        write_object(folder / "report.json", {"world": project.config["world"], "rows": results,
                     "palette": palette_file.name if palette_file else None, "materials": materials or {}})
    return {"output": str(output), "sources": [r["file"] for r in results]}
