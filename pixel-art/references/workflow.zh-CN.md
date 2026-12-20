# 输入与输出

[English](workflow.md) · **简体中文**

以下命令使用 [pixel_art.py](../scripts/pixel_art.py)，从游戏项目根运行。`--project` 指向包含 `project.json` 的美术目录，默认 `Art`。

## 绘制输入

用文本编写 [PixelSpec](../vendor/codeart2d/references/schemas/codeart.schema.json)。[宝箱](../examples/chest.pixelspec.json)展示多层、变体与循环。以下为简单的材质取色示例。

```json
{
  "schema": "codeart2d.pixelspec.v1",
  "canvas": [8, 8],
  "anchor_px": [4, 7],
  "palette": {"w": "@wood.base", "h": "@wood.highlight", "s": "@wood.shadow"},
  "layers": [
    {"name": "木板", "origin": [1, 2], "rows": ["hhhhhh", "wwwwww", "wwwwww", "ssssss"]}
  ]
}
```

- `rows` 从上至下排列，一格一字符，点或空格透明。宽画面可用 `segments` 表示连续像素，例如 `2.4w2.`。用 `origin` 定位左上角，`z` 越大越靠前，同值按数组顺序。普通透明格会露出下面的层。使用全透明色擦除下层时，分层回读若不一致会停止输出。
- `palette` 和 `variants` 支持原生 HEX 与材质引用。变体只覆盖已定义的字符。主题与材质只影响引用，显式指定整套换色盘时也会映射有对应色位的 HEX。
- `outline.mode` 支持 `none`、`solid`、`selout`。绘制外圈需留 1 像素边距并指定 `color` 对应的字符。程序描边项目默认使用 `none`。
- `frames` 可对图层设置 `dx`、`dy`、`hidden`、`rows` 等覆盖项。`clips` 按名称或从 0 起的序号编排帧，时长用 `duration_ms`，也可给 `ticks` 和 `tick_hz`。不指定时默认每帧 100 ms。重复姿势保留时长，未编入动作的帧保留在末尾。动作名写入 Tag。整数 `anchor_px` 写入全画布 `anchor` 切片的 pivot。

## 换色

换色从 PixelSpec 重新出稿，保留原图层、帧和锚点。已展平的 PNG 无法区分碰巧同色的材质。不要根据某个 RGB 擅自推断归属。

- **整盘换色**在 `draw` 传入 `--palette <目标.gpl>`。以主题母盘为源，按文件中的行序一一对应，目标盘必须等长。源盘有重复颜色时，它们须指向相同的目标色。核验成品时 `verify` 使用同一参数。可对照[林溪日间盘](../examples/woodland/palettes/day.gpl)和[夜景盘](../examples/woodland/palettes/night.gpl)。
- **材质换色**用 `--material leaves=maple` 将所有 `@leaves.色阶` 解析为同名的 `@maple.色阶`。例如[树冠](../examples/woodland/objects/oak.pixelspec.json)会变色，同色的[睡莲](../examples/woodland/objects/lily.pixelspec.json)用 `@undergrowth`，保持不变。可重复指定不同来源。未知材质、未引用的来源或缺失色阶会停止输出。
- **组合使用**先按材质名取色，再按母盘色位映射。基础色表和 `variants` 都会解析。透明像素保持透明。`report.json` 中的 `palette` 与 `materials` 记录本次操作。新稿会按目标色盘校验，项目文件保持原样。

## 命令

```text
python "<工具>" draw Art/drafts/box.pixelspec.json --theme forest --theme ruins --out Art/out/box-01
python "<工具>" verify Art/out/box-01/forest/01/source.aseprite --theme forest
python "<工具>" preview Art/drafts/original.png Art/out/box-01/forest/01/source.aseprite --background floor.png --out Art/out/review-01
python "<工具>" edit original.aseprite --frame 2 --layer 锁扣 --image latch.png --out Art/out/box-edit.aseprite
```

- `draw` 的 `--variants` 支持 `all`、`base` 或逗号分隔的名称。每个主题一个目录，保留解析出的标准 PixelSpec。每个变体一个序号目录，含分层 `source.aseprite` 和按播放顺序编号的 PNG。源文件回读合图与逐帧渲染必须相同。输出目录需全新，任何一组失败都会取消整批输出。
- `report.json` 中的 `rows` 对应预览从上到下各行，标明主题、变体、源文件、画布、图层、时长、标签和逐帧结果。`off_palette` 对比给定 PixelSpec 色表，单独验稿时为空。`outsideTheme` 列出违反项目规则的颜色与像素数。半透明像素或主题盘外色会失败，孤点只供复核。
- `preview` 按输入顺序分行，帧从左至右，底边居中对齐。背景按原寸平铺。它能对比同一像素尺度的资产，无法模拟引擎中的排序、缩放、着色器和灯光。精确拼装另按各部件锚点与偏移核对。
- `edit` 的帧号从 1 开始。提供与画布等大的单层 PNG，透明区保留透明。仅替换 RGBA 源稿里名称唯一的普通层已有图块，拒绝修改链接帧及被链接帧。输出必须是新文件。改后再次运行 `verify` 和 `preview`。
- 原生读写用于普通像素精灵，支持常用 Normal、Multiply、Screen、Darken 和 Addition 混合。复杂组透明度、动态索引色盘、特殊混合或瓦片图层用官方 Aseprite 导出并比对。未实际核实的视觉结果注明范围。
