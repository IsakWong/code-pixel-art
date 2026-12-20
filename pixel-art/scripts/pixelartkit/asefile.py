"""纯 Python 无损 `.aseprite` 二进制读写与帧合成模块。

设计目标：
- 保留原始文件头与所有未修改 chunk（调色板、Slice、FrameTags、ColorProfile、
  Tileset、Linked Cel、UserData 等）字节级无损。
- 严格遵循 Aseprite `.ase` 文件格式规范，兼容官方 Aseprite（精确 chunk 字节数、BlendMode 枚举、
  UserData 附着顺序与帧头计数）。
- 支持多帧渲染、分组图层可见性继承、Linked Cel 解析与 Multiply/Darken/Normal
  等常用混合模式，用于精确提取可见非透明像素轮廓和导出预览对比图。
"""

from __future__ import annotations

import struct
import uuid
import zlib
from dataclasses import dataclass, field
from pathlib import Path

HEADER_SIZE = 128
ASE_MAGIC = 0xA5E0
FRAME_MAGIC = 0xF1FA

HEADER_FLAG_LAYER_OPACITY = 0x01
HEADER_FLAG_LAYER_GROUPS_OPACITY = 0x02
HEADER_FLAG_LAYERS_HAVE_UUID = 0x04

CHUNK_OLD_PALETTE = 0x0004
CHUNK_LAYER = 0x2004
CHUNK_CEL = 0x2005
CHUNK_CEL_EXTRA = 0x2006
CHUNK_COLOR_PROFILE = 0x2007
CHUNK_EXTERNAL_FILES = 0x2008
CHUNK_TAGS = 0x2018
CHUNK_PALETTE = 0x2019
CHUNK_USER_DATA = 0x2020
CHUNK_SLICE = 0x2022
CHUNK_TILESET = 0x2023

LAYER_FLAG_VISIBLE = 0x01
LAYER_FLAG_EDITABLE = 0x02
LAYER_FLAG_LOCK_MOVEMENT = 0x04
LAYER_FLAG_BACKGROUND = 0x08

LAYER_TYPE_NORMAL = 0
LAYER_TYPE_GROUP = 1
LAYER_TYPE_TILEMAP = 2

CEL_TYPE_RAW = 0
CEL_TYPE_LINKED = 1
CEL_TYPE_COMPRESSED_IMAGE = 2
CEL_TYPE_COMPRESSED_TILEMAP = 3

USER_DATA_FLAG_TEXT = 0x01
USER_DATA_FLAG_COLOR = 0x02
USER_DATA_FLAG_PROPERTIES = 0x04

BLEND_NAME_TO_ID: dict[str, int] = {
    "normal": 0,
    "multiply": 1,
    "screen": 2,
    "overlay": 3,
    "darken": 4,
    "lighten": 5,
    "color_dodge": 6,
    "color_burn": 7,
    "hard_light": 8,
    "soft_light": 9,
    "difference": 10,
    "exclusion": 11,
    "hue": 12,
    "saturation": 13,
    "color": 14,
    "luminosity": 15,
    "addition": 16,
    "subtract": 17,
    "divide": 18,
}
BLEND_ID_TO_NAME: dict[int, str] = {v: k for k, v in BLEND_NAME_TO_ID.items()}


class AseFormatError(RuntimeError):
    """Aseprite 二进制格式解析或写入错误。"""


@dataclass
class AseChunk:
    chunk_type: int
    payload: bytes

    def encode(self) -> bytes:
        return struct.pack("<IH", 6 + len(self.payload), self.chunk_type) + self.payload


@dataclass
class AseFrame:
    duration_ms: int
    chunks: list[AseChunk] = field(default_factory=list)

    def encode(self) -> bytes:
        body = b"".join(chunk.encode() for chunk in self.chunks)
        count = len(self.chunks)
        old_count = count if count < 0xFFFF else 0xFFFF
        frame_size = 16 + len(body)
        header = struct.pack("<IHHH2sI", frame_size, FRAME_MAGIC, old_count, self.duration_ms, b"\x00\x00", count)
        return header + body


@dataclass
class LayerInfo:
    index: int
    chunk_index: int
    flags: int
    layer_type: int
    child_level: int
    blend_mode: int
    opacity: int
    name: str
    user_data_text: str | None = None
    user_data_chunk_index: int | None = None

    @property
    def visible(self) -> bool:
        return bool(self.flags & LAYER_FLAG_VISIBLE)

    @property
    def blend_name(self) -> str:
        return BLEND_ID_TO_NAME.get(self.blend_mode, f"blend:{self.blend_mode}")


@dataclass
class CelRecord:
    layer_index: int
    x: int
    y: int
    opacity: int
    cel_type: int
    z_index: int
    width: int = 0
    height: int = 0
    linked_frame: int | None = None
    pixels: bytes | None = None


def _read_ase_string(data: bytes, offset: int) -> tuple[str, int]:
    if offset + 2 > len(data):
        raise AseFormatError("字符串长度字段越界")
    (length,) = struct.unpack_from("<H", data, offset)
    offset += 2
    end = offset + length
    if end > len(data):
        raise AseFormatError("字符串内容越界")
    return data[offset:end].decode("utf-8", errors="replace"), end


def _encode_ase_string(text: str) -> bytes:
    raw = text.encode("utf-8")
    if len(raw) > 0xFFFF:
        raise AseFormatError("字符串长度超过 65535 字节")
    return struct.pack("<H", len(raw)) + raw


def parse_user_data_text(payload: bytes) -> str | None:
    if len(payload) < 4:
        return None
    (flags,) = struct.unpack_from("<I", payload, 0)
    if flags & USER_DATA_FLAG_TEXT:
        text, _ = _read_ase_string(payload, 4)
        return text
    return None


def build_user_data_chunk(text: str) -> AseChunk:
    payload = struct.pack("<I", USER_DATA_FLAG_TEXT) + _encode_ase_string(text)
    return AseChunk(CHUNK_USER_DATA, payload)


def build_layer_chunk(
    name: str,
    *,
    visible: bool = True,
    editable: bool = True,
    blend_mode: int = 1,
    opacity: int = 255,
    child_level: int = 0,
    include_uuid: bool = False,
) -> AseChunk:
    flags = 0
    if visible:
        flags |= LAYER_FLAG_VISIBLE
    if editable:
        flags |= LAYER_FLAG_EDITABLE
    opacity_byte = max(0, min(255, int(opacity)))
    payload = (
        struct.pack(
            "<HHHHHHB3s",
            flags,
            LAYER_TYPE_NORMAL,
            child_level,
            0,
            0,
            blend_mode,
            opacity_byte,
            b"\x00\x00\x00",
        )
        + _encode_ase_string(name)
    )
    if include_uuid:
        payload += uuid.uuid4().bytes
    return AseChunk(CHUNK_LAYER, payload)


def build_compressed_cel_chunk(
    layer_index: int,
    x: int,
    y: int,
    width: int,
    height: int,
    rgba_pixels: bytes,
    *,
    opacity: int = 255,
    z_index: int = 0,
) -> AseChunk:
    if len(rgba_pixels) != width * height * 4:
        raise AseFormatError(
            f"RGBA 像素长度不匹配：期望 {width * height * 4}，实际 {len(rgba_pixels)}"
        )
    compressed = zlib.compress(rgba_pixels, level=6)
    header = struct.pack(
        "<HhhB Hh5sHH",
        layer_index,
        x,
        y,
        max(0, min(255, int(opacity))),
        CEL_TYPE_COMPRESSED_IMAGE,
        z_index,
        b"\x00\x00\x00\x00\x00",
        width,
        height,
    )
    return AseChunk(CHUNK_CEL, header + compressed)


def _patch_cel_layer_index(payload: bytes, new_layer_index: int) -> bytes:
    if len(payload) < 2:
        raise AseFormatError("Cel chunk 长度不足")
    return struct.pack("<H", new_layer_index) + payload[2:]


def _mul_u8(a: int, b: int) -> int:
    t = a * b + 0x80
    return ((t >> 8) + t) >> 8


def _blend_normal(dst: tuple[int, int, int, int], src: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    sr, sg, sb, sa = src
    if sa == 0:
        return dst
    dr, dg, db, da = dst
    if da == 0:
        return src
    if sa == 255:
        return src

    in_a = sa / 255.0
    out_a_f = sa + da * (1.0 - in_a)
    out_a = max(0, min(255, int(round(out_a_f))))
    if out_a == 0:
        return (0, 0, 0, 0)
    prev_a = (da * (1.0 - in_a)) / 255.0
    inv = 255.0 / out_a
    r = max(0, min(255, int(round((sr * in_a + dr * prev_a) * inv))))
    g = max(0, min(255, int(round((sg * in_a + dg * prev_a) * inv))))
    b = max(0, min(255, int(round((sb * in_a + db * prev_a) * inv))))
    return (r, g, b, out_a)


def blend_pixel(
    blend_mode: int,
    dst: tuple[int, int, int, int],
    src: tuple[int, int, int, int],
) -> tuple[int, int, int, int]:
    """Aseprite 逐像素混合。"""
    sr, sg, sb, sa = src
    if sa == 0:
        return dst
    dr, dg, db, da = dst
    if da == 0:
        return src

    if blend_mode == 0:  # Normal
        return _blend_normal(dst, src)
    if blend_mode == 1:  # Multiply
        mixed = (_mul_u8(sr, dr), _mul_u8(sg, dg), _mul_u8(sb, db), sa)
        return _blend_normal(dst, mixed)
    if blend_mode == 4:  # Darken
        mixed = (min(sr, dr), min(sg, dg), min(sb, db), sa)
        return _blend_normal(dst, mixed)
    if blend_mode == 2:  # Screen
        mixed = (
            255 - _mul_u8(255 - sr, 255 - dr),
            255 - _mul_u8(255 - sg, 255 - dg),
            255 - _mul_u8(255 - sb, 255 - db),
            sa,
        )
        return _blend_normal(dst, mixed)
    if blend_mode == 16:  # Addition
        mixed = (min(255, sr + dr), min(255, sg + dg), min(255, sb + db), sa)
        return _blend_normal(dst, mixed)
    return _blend_normal(dst, src)


def _unpack_cel_pixels(
    payload: bytes,
    width: int,
    height: int,
    color_depth: int,
    palette: list[tuple[int, int, int, int]] | None,
    transparent_index: int,
) -> bytes:
    count = width * height
    if color_depth == 32:
        need = count * 4
        return payload[:need].ljust(need, b"\x00")
    if color_depth == 16:
        out = bytearray(count * 4)
        for i in range(count):
            gray = payload[i * 2] if i * 2 < len(payload) else 0
            alpha = payload[i * 2 + 1] if i * 2 + 1 < len(payload) else 0
            out[i * 4 : i * 4 + 4] = bytes((gray, gray, gray, alpha))
        return bytes(out)
    if color_depth == 8:
        if not palette:
            raise AseFormatError("索引色 Aseprite 缺少调色板")
        out = bytearray(count * 4)
        for i in range(count):
            idx = payload[i] if i < len(payload) else transparent_index
            if idx == transparent_index:
                continue
            if idx < len(palette):
                out[i * 4 : i * 4 + 4] = bytes(palette[idx])
        return bytes(out)
    raise AseFormatError(f"不支持的色深：{color_depth}bpp")


class AseDocument:
    """无损 `.aseprite` 文档对象。"""

    def __init__(self, header: bytearray, frames: list[AseFrame]) -> None:
        if len(header) != HEADER_SIZE:
            raise AseFormatError(f"文件头长度错误：{len(header)}")
        self._header = header
        self.frames = frames

    @classmethod
    def load(cls, path: Path) -> "AseDocument":
        return cls.from_bytes(path.read_bytes())

    @classmethod
    def from_bytes(cls, data: bytes) -> "AseDocument":
        if len(data) < HEADER_SIZE:
            raise AseFormatError("文件长度不足 128 字节")
        magic, frame_count = struct.unpack_from("<HH", data, 4)
        if magic != ASE_MAGIC:
            raise AseFormatError(f"非法的 Aseprite 文件魔数：0x{magic:04X}")

        header = bytearray(data[:HEADER_SIZE])
        frames: list[AseFrame] = []
        offset = HEADER_SIZE

        for frame_idx in range(frame_count):
            if offset + 16 > len(data):
                raise AseFormatError(f"第 {frame_idx} 帧头越界")
            frame_size, frame_magic, old_chunks, duration, _, new_chunks = struct.unpack_from(
                "<IHHH2sI", data, offset
            )
            if frame_magic != FRAME_MAGIC:
                raise AseFormatError(f"第 {frame_idx} 帧魔数无效：0x{frame_magic:04X}")
            if frame_size < 16 or offset + frame_size > len(data):
                raise AseFormatError(f"第 {frame_idx} 帧尺寸越界：{frame_size}")

            chunk_count = new_chunks if (old_chunks == 0xFFFF or new_chunks != 0) else old_chunks
            chunk_offset = offset + 16
            frame_end = offset + frame_size
            chunks: list[AseChunk] = []

            for _ in range(chunk_count):
                if chunk_offset + 6 > frame_end:
                    raise AseFormatError(f"第 {frame_idx} 帧 chunk 头越界")
                chunk_size, chunk_type = struct.unpack_from("<IH", data, chunk_offset)
                if chunk_size < 6 or chunk_offset + chunk_size > frame_end:
                    raise AseFormatError(f"第 {frame_idx} 帧 chunk 长度异常：{chunk_size}")
                payload = data[chunk_offset + 6 : chunk_offset + chunk_size]
                chunks.append(AseChunk(chunk_type, payload))
                chunk_offset += chunk_size

            frames.append(AseFrame(duration_ms=duration, chunks=chunks))
            offset = frame_end

        return cls(header, frames)

    def to_bytes(self) -> bytes:
        header = bytearray(self._header)
        frame_bytes = b"".join(frame.encode() for frame in self.frames)
        total_size = HEADER_SIZE + len(frame_bytes)
        struct.pack_into("<I", header, 0, total_size)
        struct.pack_into("<H", header, 6, len(self.frames))
        return bytes(header) + frame_bytes

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.to_bytes())

    @property
    def width(self) -> int:
        return struct.unpack_from("<H", self._header, 8)[0]

    @property
    def height(self) -> int:
        return struct.unpack_from("<H", self._header, 10)[0]

    @property
    def color_depth(self) -> int:
        return struct.unpack_from("<H", self._header, 12)[0]

    @property
    def flags(self) -> int:
        return struct.unpack_from("<I", self._header, 14)[0]

    @flags.setter
    def flags(self, value: int) -> None:
        struct.pack_into("<I", self._header, 14, value)

    @property
    def transparent_index(self) -> int:
        return self._header[28]

    @property
    def has_layer_opacity(self) -> bool:
        return bool(self.flags & HEADER_FLAG_LAYER_OPACITY)

    @property
    def layers_have_uuid(self) -> bool:
        return bool(self.flags & HEADER_FLAG_LAYERS_HAVE_UUID)

    def slice_headers(self) -> list[tuple[str, int]]:
        """保留 Slice 重名和实际关键帧数，供固定挂点检查。"""
        result = []
        for frame in self.frames:
            for chunk in frame.chunks:
                if chunk.chunk_type == CHUNK_SLICE:
                    name, _ = _read_ase_string(chunk.payload, 12)
                    result.append((name, struct.unpack_from("<I", chunk.payload)[0]))
        return result

    def layers(self) -> list[LayerInfo]:
        """解析 Frame 0 中的图层列表及其关联的 UserData 文本。"""
        if not self.frames:
            return []
        chunks = self.frames[0].chunks
        result: list[LayerInfo] = []
        layer_idx = 0
        for ci, chunk in enumerate(chunks):
            if chunk.chunk_type != CHUNK_LAYER:
                continue
            payload = chunk.payload
            if len(payload) < 18:
                raise AseFormatError(f"Layer chunk {layer_idx} 长度不足")
            flags, layer_type, child_level, _, _, blend_mode, opacity = struct.unpack_from(
                "<HHHHHHB", payload, 0
            )
            # Aseprite NOTE.6：普通组未启用透明度时可能写入占位值 0。
            opacity_flag = HEADER_FLAG_LAYER_GROUPS_OPACITY if layer_type == LAYER_TYPE_GROUP else HEADER_FLAG_LAYER_OPACITY
            if not self.flags & opacity_flag:
                opacity = 255
            name, _ = _read_ase_string(payload, 16)

            ud_text: str | None = None
            ud_ci: int | None = None
            if ci + 1 < len(chunks) and chunks[ci + 1].chunk_type == CHUNK_USER_DATA:
                ud_ci = ci + 1
                ud_text = parse_user_data_text(chunks[ci + 1].payload)

            result.append(
                LayerInfo(
                    index=layer_idx,
                    chunk_index=ci,
                    flags=flags,
                    layer_type=layer_type,
                    child_level=child_level,
                    blend_mode=blend_mode,
                    opacity=opacity,
                    name=name,
                    user_data_text=ud_text,
                    user_data_chunk_index=ud_ci,
                )
            )
            layer_idx += 1
        return result

    def find_layers_by_name(self, name: str, *, case_sensitive: bool = False) -> list[LayerInfo]:
        target = name if case_sensitive else name.lower()
        matches: list[LayerInfo] = []
        for layer in self.layers():
            candidate = layer.name if case_sensitive else layer.name.lower()
            if candidate == target:
                matches.append(layer)
        return matches

    def frame_tags(self) -> list[dict[str, int | str]]:
        """解析文档中的 FrameTags（0-based from/to 帧区间）。"""
        tags: list[dict[str, int | str]] = []
        for frame in self.frames:
            for chunk in frame.chunks:
                if chunk.chunk_type != CHUNK_TAGS or len(chunk.payload) < 10:
                    continue
                (count,) = struct.unpack_from("<H", chunk.payload, 0)
                offset = 10
                for _ in range(count):
                    if offset + 19 > len(chunk.payload):
                        break
                    start, end = struct.unpack_from("<HH", chunk.payload, offset)
                    direction = chunk.payload[offset + 4]
                    name, offset = _read_ase_string(chunk.payload, offset + 17)
                    tags.append({"name": name, "from": start, "to": end, "direction": direction})
        return tags

    def _effective_layer_visibility(self, layers: list[LayerInfo]) -> list[bool]:
        """按 child_level 计算分组继承后的有效可见性。"""
        effective: list[bool] = []
        group_vis_stack: list[bool] = []
        for layer in layers:
            level = layer.child_level
            del group_vis_stack[level:]
            parent_vis = all(group_vis_stack) if group_vis_stack else True
            cur_vis = parent_vis and layer.visible and layer.opacity > 0
            effective.append(cur_vis)
            if layer.layer_type == LAYER_TYPE_GROUP:
                group_vis_stack.append(cur_vis)
        return effective

    def _parse_palette(self) -> list[tuple[int, int, int, int]] | None:
        palette: list[tuple[int, int, int, int]] | None = None
        for frame in self.frames:
            for chunk in frame.chunks:
                if chunk.chunk_type == CHUNK_PALETTE and len(chunk.payload) >= 20:
                    total_size, first, last = struct.unpack_from("<III", chunk.payload, 0)
                    if palette is None:
                        palette = [(0, 0, 0, 0)] * max(total_size, last + 1)
                    elif len(palette) < max(total_size, last + 1):
                        palette.extend([(0, 0, 0, 0)] * (max(total_size, last + 1) - len(palette)))
                    off = 20
                    for idx in range(first, last + 1):
                        if off + 6 > len(chunk.payload):
                            break
                        entry_flags = struct.unpack_from("<H", chunk.payload, off)[0]
                        r, g, b, a = chunk.payload[off + 2 : off + 6]
                        palette[idx] = (r, g, b, a)
                        off += 6
                        if entry_flags & 1:
                            _, off = _read_ase_string(chunk.payload, off)
                elif chunk.chunk_type == CHUNK_OLD_PALETTE and palette is None and len(chunk.payload) >= 2:
                    packets = struct.unpack_from("<H", chunk.payload, 0)[0]
                    off = 2
                    entries: list[tuple[int, int, int, int]] = []
                    for _ in range(packets):
                        if off + 2 > len(chunk.payload):
                            break
                        skip = chunk.payload[off]
                        count = chunk.payload[off + 1] or 256
                        off += 2
                        entries.extend([(0, 0, 0, 255)] * skip)
                        for _ in range(count):
                            if off + 3 > len(chunk.payload):
                                break
                            r, g, b = chunk.payload[off : off + 3]
                            entries.append((r, g, b, 255))
                            off += 3
                    palette = entries
        return palette

    def _collect_frame_cels(self) -> list[dict[int, CelRecord]]:
        """解析全部帧的 Cel，支持 Raw、CompressedImage 与 Linked Cel。"""
        palette = self._parse_palette()
        per_frame: list[dict[int, CelRecord]] = []

        for frame_idx, frame in enumerate(self.frames):
            cels: dict[int, CelRecord] = {}
            for chunk in frame.chunks:
                if chunk.chunk_type != CHUNK_CEL:
                    continue
                payload = chunk.payload
                if len(payload) < 16:
                    continue
                layer_index, x, y, opacity, cel_type, z_index = struct.unpack_from(
                    "<HhhBHh", payload, 0
                )
                if cel_type == CEL_TYPE_LINKED:
                    if len(payload) < 18:
                        continue
                    (linked_frame,) = struct.unpack_from("<H", payload, 16)
                    if 0 <= linked_frame < len(per_frame) and layer_index in per_frame[linked_frame]:
                        src = per_frame[linked_frame][layer_index]
                        cels[layer_index] = CelRecord(
                            layer_index=layer_index,
                            x=x,
                            y=y,
                            opacity=opacity,
                            cel_type=CEL_TYPE_LINKED,
                            z_index=z_index,
                            width=src.width,
                            height=src.height,
                            linked_frame=linked_frame,
                            pixels=src.pixels,
                        )
                elif cel_type in (CEL_TYPE_RAW, CEL_TYPE_COMPRESSED_IMAGE):
                    if len(payload) < 20:
                        continue
                    cw, ch = struct.unpack_from("<HH", payload, 16)
                    raw = payload[20:]
                    if cel_type == CEL_TYPE_COMPRESSED_IMAGE:
                        try:
                            raw = zlib.decompress(raw)
                        except zlib.error as exc:
                            raise AseFormatError(
                                f"第 {frame_idx} 帧图层 {layer_index} cel 解压失败：{exc}"
                            ) from exc
                    pixels = _unpack_cel_pixels(
                        raw, cw, ch, self.color_depth, palette, self.transparent_index
                    )
                    cels[layer_index] = CelRecord(
                        layer_index=layer_index,
                        x=x,
                        y=y,
                        opacity=opacity,
                        cel_type=cel_type,
                        z_index=z_index,
                        width=cw,
                        height=ch,
                        pixels=pixels,
                    )
            per_frame.append(cels)
        return per_frame

    def composite_frame(
        self,
        frame_index: int,
        *,
        exclude_layer_indices: set[int] | None = None,
        only_layer_indices: set[int] | None = None,
        cels_cache: list[dict[int, CelRecord]] | None = None,
    ) -> bytearray:
        """合成指定帧为画布尺寸的 RGBA 字节数组。"""
        layers = self.layers()
        visibility = self._effective_layer_visibility(layers)
        all_cels = cels_cache if cels_cache is not None else self._collect_frame_cels()
        frame_cels = all_cels[frame_index]

        width, height = self.width, self.height
        canvas = bytearray(width * height * 4)

        # 按 Aseprite 规则：按 layer_index + z_index 排序，同阶保持 layer_index 升序
        ordered: list[tuple[int, int, LayerInfo, CelRecord]] = []
        for layer in layers:
            if layer.layer_type != LAYER_TYPE_NORMAL:
                continue
            if only_layer_indices is not None:
                if layer.index not in only_layer_indices:
                    continue
            else:
                if not visibility[layer.index]:
                    continue
                if exclude_layer_indices and layer.index in exclude_layer_indices:
                    continue
            cel = frame_cels.get(layer.index)
            if cel is None or cel.pixels is None or cel.width <= 0 or cel.height <= 0:
                continue
            ordered.append((layer.index + cel.z_index, layer.index, layer, cel))

        ordered.sort(key=lambda item: (item[0], item[1]))

        for _, _, layer, cel in ordered:
            pixels = cel.pixels
            assert pixels is not None
            layer_op = layer.opacity
            cel_op = cel.opacity
            blend_mode = layer.blend_mode

            for row in range(cel.height):
                cy = cel.y + row
                if cy < 0 or cy >= height:
                    continue
                src_row = row * cel.width
                dst_row = cy * width
                for col in range(cel.width):
                    cx = cel.x + col
                    if cx < 0 or cx >= width:
                        continue
                    si = (src_row + col) * 4
                    sa = pixels[si + 3]
                    if sa == 0:
                        continue
                    eff_a = _mul_u8(_mul_u8(sa, layer_op), cel_op)
                    if eff_a == 0:
                        continue
                    di = (dst_row + cx) * 4
                    dst_px = (canvas[di], canvas[di + 1], canvas[di + 2], canvas[di + 3])
                    src_px = (pixels[si], pixels[si + 1], pixels[si + 2], eff_a)
                    out_px = blend_pixel(blend_mode, dst_px, src_px)
                    canvas[di] = out_px[0]
                    canvas[di + 1] = out_px[1]
                    canvas[di + 2] = out_px[2]
                    canvas[di + 3] = out_px[3]

        return canvas

    def remove_layer(self, layer_index: int) -> None:
        """无损移除指定索引的普通图像图层及其所有帧 cel，并修正高层 cel 的索引。"""
        layers = self.layers()
        if layer_index < 0 or layer_index >= len(layers):
            raise AseFormatError(f"图层索引越界：{layer_index}")
        target = layers[layer_index]
        if target.layer_type == LAYER_TYPE_GROUP:
            raise AseFormatError(f"拒绝移除图层组：{target.name}")

        # 1. 从 Frame 0 移除目标 Layer chunk 及紧随其后的 UserData chunk
        frame0 = self.frames[0]
        remove_indices = {target.chunk_index}
        if target.user_data_chunk_index is not None:
            remove_indices.add(target.user_data_chunk_index)
        frame0.chunks = [c for idx, c in enumerate(frame0.chunks) if idx not in remove_indices]

        # 2. 遍历每一帧：移除属于该层的 cel（及附属 CelExtra/UserData），重映射更高层索引
        for frame in self.frames:
            new_chunks: list[AseChunk] = []
            skip_cel_attachments = False
            for chunk in frame.chunks:
                if skip_cel_attachments:
                    if chunk.chunk_type in (CHUNK_CEL_EXTRA, CHUNK_USER_DATA):
                        continue
                    skip_cel_attachments = False

                if chunk.chunk_type == CHUNK_CEL and len(chunk.payload) >= 2:
                    (cel_layer_idx,) = struct.unpack_from("<H", chunk.payload, 0)
                    if cel_layer_idx == layer_index:
                        skip_cel_attachments = True
                        continue
                    if cel_layer_idx > layer_index:
                        new_chunks.append(
                            AseChunk(CHUNK_CEL, _patch_cel_layer_index(chunk.payload, cel_layer_idx - 1))
                        )
                        continue
                new_chunks.append(chunk)
            frame.chunks = new_chunks

    def append_top_layer(
        self,
        name: str,
        *,
        blend_mode: int = 1,
        opacity: int = 255,
        user_data_text: str | None = None,
        per_frame_cels: list[tuple[int, int, int, int, bytes] | None],
    ) -> int:
        """在图层栈顶部追加一个新图层并为每帧写入压缩 cel，不改动原有图层索引。"""
        if not self.frames:
            raise AseFormatError("源文件不包含任何帧")
        if len(per_frame_cels) != len(self.frames):
            raise AseFormatError("每帧 cel 数量与帧数不一致")

        # 确保启用 HasLayerOpacity 标记
        self.flags = self.flags | HEADER_FLAG_LAYER_OPACITY

        layers = self.layers()
        new_layer_index = len(layers)

        frame0 = self.frames[0]
        if layers:
            last = layers[-1]
            insert_at = (
                last.user_data_chunk_index + 1
                if last.user_data_chunk_index is not None
                else last.chunk_index + 1
            )
        else:
            # 没有任何层时插在第一个 cel 之前
            insert_at = len(frame0.chunks)
            for idx, chunk in enumerate(frame0.chunks):
                if chunk.chunk_type == CHUNK_CEL:
                    insert_at = idx
                    break

        layer_chunk = build_layer_chunk(
            name,
            visible=True,
            editable=True,
            blend_mode=blend_mode,
            opacity=opacity,
            child_level=0,
            include_uuid=self.layers_have_uuid,
        )
        inserted = [layer_chunk]
        if user_data_text is not None:
            inserted.append(build_user_data_chunk(user_data_text))
        frame0.chunks[insert_at:insert_at] = inserted

        for frame_idx, cel_spec in enumerate(per_frame_cels):
            if cel_spec is None:
                continue
            cx, cy, cw, ch, rgba = cel_spec
            if cw <= 0 or ch <= 0:
                continue
            cel_chunk = build_compressed_cel_chunk(
                new_layer_index,
                cx,
                cy,
                cw,
                ch,
                rgba,
                opacity=255,
            )
            self.frames[frame_idx].chunks.append(cel_chunk)

        return new_layer_index
