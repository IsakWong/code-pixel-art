"""在 sRGB 中保留色相和饱和度，仅调整亮度。"""

from functools import lru_cache

RGB = tuple[int, int, int]


def rgb(hex_color: str) -> RGB:
    r, g, b = bytes.fromhex(hex_color[1:7])
    return r, g, b


def is_shade(base: RGB, color: RGB) -> bool:
    """判断是否存在同一倍率使三个通道量化到目标值，含半阶向上取整。

    通道 c 取整为 n 时，倍率位于 [(n-.5)/c, (n+.5)/c)。
    同时限制 V <= 255，禁止靠单独截断高光通道改变饱和度。
    """
    peak = max(base)
    if not peak:
        return color == base
    # 以两倍倍率计算，所有边界均来自 8 位整数，无需人为设置色差阈值。
    low, high = 0.0, float("inf")
    for c, n in zip(base, color):
        if c == 0:
            if n:
                return False
            continue
        low = max(low, (2 * n - 1) / c)
        high = min(high, (2 * n + 1) / c)
        if low >= high:
            return False
    return low <= 510 / peak


def quantize_value(base: RGB, color: RGB) -> RGB:
    """用选定的母盘主色和输入的 V 生成色阶。已合法的舍入结果原样保留。"""
    if is_shade(base, color):
        return color
    peak = max(base)
    if not peak:
        raise ValueError("纯黑只能生成黑色。中性灰请选灰色或白色主色。")
    value = max(color)
    r, g, b = ((2 * c * value + peak) // (2 * peak) for c in base)
    return r, g, b


@lru_cache(maxsize=65536)
def shade_bases(color: RGB, palette: tuple[str, ...]) -> tuple[str, ...]:
    """同一低明度颜色可能来自多个主色，按明度距离排列候选。"""
    matches = (h for h in palette if is_shade(rgb(h), color))
    return tuple(sorted(matches, key=lambda h: abs(max(rgb(h)) - max(color))))
