# 项目与材质

[English](project.md) · **简体中文**

## 先确认项目已有的规则

在项目的美术目录找 `project.json`、母盘、材质、同类定稿与绘制源文件。确认世界像素密度、地块尺寸、角色身高、视角、材质、受光方向和源稿描边。屏幕 UI、特效、遮罩采用各自的项目规格。需要建立全新目录时使用以下命令，路径可含空格和中文。

```text
python "<工具>" init --project Art --ppu 32 --tile-size 16 16 --perspective side-view --theme forest --theme ruins
python "<工具>" add-theme winter --project Art
python "<工具>" check --project Art --theme forest
```

`--ppu` 指每个世界单位的像素数，`--tile-size` 指一格的像素宽高。例中一格宽 16 像素，实际宽度是 0.5 世界单位。画布允许大于占地。不要把对象强制缩放到一格。保留美术原寸，在引擎内另查导入 PPU、父级缩放、过滤和落点。

- 空目录使用 `init`。提供 `--master <文件.gpl>` 时复制该母盘，材质由项目定义。未提供时生成可修改的示例母盘与木、黄铜、玉石、板岩四套材质。
- 已有美术目录直接按下面的配置指向现有文件，保留原有目录和色盘。新建主题可用 `add-theme`。每个主题都对应一个 `themes/<名称>/theme.json`，新增后自动发现，无需另维护清单。
- `drafts/` 存放可复现的输入，`references/` 放项目公共标杆，`themes/<名称>/references/` 放主题标杆。只读参考图不写回成品。项目自行决定输出与正式源稿位置。

## 公共规则

```json
{
  "version": 1,
  "world": {
    "ppu": 32,
    "tileSize": [16, 16],
    "perspective": "side-view",
    "outline": "none",
    "filter": "nearest"
  },
  "palette": {
    "master": "palettes/world-master.gpl",
    "materials": "materials",
    "shading": "fixed-hs"
  },
  "output": {"previewScale": 4}
}
```

所有配置路径相对美术目录。世界尺度由项目共享。视角、光源、描边与过滤供画师和 Agent 决策，不会自动调整几何或编辑引擎。预览放大倍数不影响源稿。

## 多主题继承

例子来自 `themes/forest/theme.json`。可选的 `palette` 字段按键覆盖公共配置，其余字段用于指导创作。

```json
{
  "description": "深绿树冠与低饱和石墙，交互点留暖色。",
  "lighting": "左上方漫射光，叶簇成组受光。",
  "references": "themes/forest/references"
}
```

- 每个主题先读公共材质，再以 `themes/<名称>/materials/` 中同名文件替换整套材质。独立母盘的主题可同时指定 `palette.master` 和 `palette.materials`，避免公共色与主题色混用。
- `draw --theme` 优先于素材的顶层 `theme`。只有一个主题时可以省略。多主题未给出目标时工具提示选择。重复传 `--theme` 可同时试画。项目中没有全局可变的“当前主题”。
- `variants` 是单件资产的局部配色。主题改变木材时，同一主题的所有木制品一起受影响。只换宝箱包角时用变体。改动材质后重新生成候选，不会改写已交付的源稿。

## 母盘与材质

母盘用 GIMP Palette（GPL）格式。材质文件按文件名引用，例如 `wood.json` 中有以下字段。

```json
{"occlusion": "#24140C", "shadow": "#5A321E", "base": "#905030", "highlight": "#C66E42"}
```

四格依次为遮蔽、阴影、本色、受光，明度逐级增加。也可使用同顺序的 `wood.gpl` 或 `mat-wood.gpl`，后续独立取色格依次为 `accent1`、`accent2` 等。若同名 JSON 的 `file` 明确指向该 GPL，它是索引，跳过重复读取。引用写成 `@wood.base` 或 `@wood.accent1`。本色和独立配色必须来自母盘。

| shading | 实体像素允许的颜色 |
|---|---|
| `strict` | 仅母盘精确色值 |
| `fixed-hs` | 母盘原色及仅调整 HSV 明度 V 的颜色，考虑 8 位量化 |
| `manual` | 母盘原色及明确配置的材质明暗色，可偏移色相 |

要临时试色可用[整盘换色或材质换色](workflow.zh-CN.md#换色)。母盘外的明暗色没有固定色位。`fixed-hs` 允许对明确引用的材质明暗按原明度比例和目标本色的色相、饱和度重算。无法定位的裸色会报错。`manual` 中自行调出的盘外色可用主题独立母盘与材质覆盖。

自动校验只能确认颜色符合规则。某个暗色可能来自多个本色，需结合图层和实际表面复核材质。
