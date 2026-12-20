"""仅在需要渲染或解析像素颜色时装入随附的 codeart2d。"""

import sys
from pathlib import Path

# 上游渲染器也会把脚本目录加入搜索路径，装入后恢复调用方的路径。
_paths = sys.path.copy()
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "vendor/codeart2d/scripts"))
try:
    import codeart_core as core
    import forge_core
    import render_pixelspec as ps
finally:
    sys.path[:] = _paths
