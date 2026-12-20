---
name: pixel-art
description: 用于游戏像素美术项目初始化、多主题绘制、色盘换色、材质换色和验收。使用 PixelSpec 制作或评审地图瓦片、场景物件、精灵、图标和逐帧动画，读写分层 Aseprite，在 Three.js 预览投影和接触 AO，按项目 PPU、标杆、材质和背景检查原寸表现。
---

# code-pixel-art 像素美术

[English](SKILL.md) · **简体中文**

使用 `$pixel-art` 时，按用户要求的语言回复。先确定用户要的是评审、候选稿、修改源稿还是引擎接入。只读评审只给证据和建议。接续已有资产时，先打开当前使用的源稿和同尺度标杆，核对画布、可见边界、锚点、图层、标签和帧时长。已有手调稿的像素优先于过期绘制参数。

## 安装与入口

完整复制 `pixel-art/` 到 Agent 的技能目录，保留 `vendor/` 及其[许可](vendor/codeart2d/LICENSE)。只需 Python 3.10+。从项目根运行，以下 `<技能目录>` 指本文件所在目录，`<工具>` 指其中的 [scripts/pixel_art.py](scripts/pixel_art.py)。使用独立 Python 环境时，绘制前用同一解释器安装[依赖](requirements.txt)。

```text
python -m pip install -r "<技能目录>/requirements.txt"
python "<工具>" --help
python "<工具>" check --project Art
```

初始化和读配置只用标准库。绘制使用随附的 [codeart2d 核心](vendor/codeart2d/ORIGIN)、NumPy 与 Pillow，无需另装技能、图像服务、Aseprite 软件或游戏引擎。

## 按任务工作

1. **建项目或新增主题**。按[项目与材质](references/project.zh-CN.md)确认 PPU、每格像素、视角、光照、描边、色阶规则和已有色盘。可从用户的项目规范和标杆确定的值直接沿用。只在用户要建立新项目时执行 `init`，已有项目用 `check` 或 `add-theme`。
2. **绘制或重画**。先读[绘制与评审](references/art.zh-CN.md)，按[输入与输出](references/workflow.zh-CN.md)写 PixelSpec。按实际主题取材质，用 `draw` 输出分层源稿与逐帧图。新参数与绘制源文件留在项目内。主题可同时指定，每份资产独立选择，避免把用户的全项目风格改成一件资产的局部要求。
3. **旧稿修改**。对已有分层稿只改指定帧与图层。用 `edit` 写新文件，保留原件，核对未改帧、锚点和动作标签。未明确要求替换时交付候选稿。
4. **检查和交付**。用 `verify` 核对每帧用色与透明度。用 `preview` 在目标底图上放入现役邻件和原稿，对比 1× 原寸与最近邻放大图。动画另看极端帧、节奏和循环。说明采用的主题、程序绘制来源、改动和验证范围，区分源稿、引擎导入、实机表现。

## 选色与交互预览

选项目母盘时查阅 [50 套色盘及来源](palettes/README.zh-CN.md)，用 `init --master <原盘.gpl>` 引入新项目，再配置材质。试色前区分原始母盘和按目标主题色位排列的换色盘。色数相同也要核对色位含义。

打开[在线预览](https://isakwong.github.io/code-pixel-art/)或本地 [viewer/index.html](viewer/index.html) 切换场景与精灵，拖入透明 PNG 可以检查落地感。分开调方向投影和接触 AO，按住空格比较无光影的原图。已带阴影的稿件避免重复投影。原生色位映射可用 `draw --palette` 复现，近似换色只供挑选。导出的预览 PNG 含背景和光影，保留绘制源稿独立交付。离线预览使用随附的 [Three.js](vendor/three/ORIGIN) 与 [MIT 许可](vendor/three/LICENSE)。

## 试画地图与换色

[夜猫街与天台黑猫](viewer/index.html#neonroof)展示两幅 512×288 的侧视场景。按[同一提示词和布局](examples/neonroof/map.json)比较[三套 65 色方案](examples/neonroof/preview/compare.png)。关闭「城市光影」检查原图，再分别观察灯牌、窗灯和河面。用[切片表](examples/neonroof/preview/atlas.json)从透明图集取出 48×48 精灵。运行 `python "<技能目录>/examples/neonroof/scene.py" --out demo/neonroof` 可复现底图、图集和分层源稿。

[蓝藻钟乳洞](viewer/index.html#grotto)展示 16 PPU 横版场景、8×8 岩沿瓦片和[单件精灵](examples/grotto/preview/objects-x3.png)。运行 `python "<技能目录>/examples/grotto/scene.py" --out demo/grotto` 生成底稿、分层源稿和水面遮罩。[摆放表](examples/grotto/map.json)中水面之后的物件会遮挡倒影。先核对[原色底稿](examples/grotto/preview/scene.png)，再分别开关局部发光和水面倒影。渲染后的混合色不参与底稿色盘校验。

[屋顶种子铺](viewer/index.html#seedshop)演示 32 PPU、64×32 菱形格与 [Pear36](palettes/world/pear36.gpl) 材质。运行 `python "<技能目录>/examples/seedshop/scene.py" --out demo/seedshop` 生成分层整景、独立精灵、透明图集和光照遮罩。[摆放表](examples/seedshop/map.json)按绘制顺序记录 `[素材名,u,v,z]`。锚点相对 `origin` 向右偏移 `u-v`，向下偏移 `floor((u+v)/2)-z`。每格沿 u 或 v 增加 32，z 是离地像素高度。家具的 `tops` 记录局部起点、两轴跨度和台面高度，`feet` 记录相对锚点的屏幕偏移与接触半径。先核对[原色场景](examples/seedshop/preview/scene.png)和[切片](examples/seedshop/preview/atlas.json)，再调左窗采光和接触 AO。给[育苗架](examples/seedshop/objects/rack.pixelspec.json)单独试色时可用 `draw --material wood=brass`。

[鲸跃港 · 横版 2D](viewer/index.html#whaleport)使用同一份[提示词与摆放表](examples/whaleport/map.json)比较[四套 64 色](examples/whaleport/preview/full.png)和[四套限色盘](examples/whaleport/preview/limited.png)。按表中顺序和锚点叠放，保持侧视平台的高度。切换「图集」查看 [40 件精灵](examples/whaleport/preview/objects-x4.png)，按[切片表](examples/whaleport/preview/atlas.json)取用 32×32 原图。横版整图保留原画光影，单件精灵可调投影和接触 AO。

```text
python "<技能目录>/examples/whaleport/scene.py" --out demo/whaleport
python "<技能目录>/viewer/pack.py"
```

第一条命令生成各色盘的场景、透明图集和分层源稿。第二条在修改随附范例后更新网页离线数据。

[林溪小屋](examples/woodland/preview/scene-x4.png)自带[项目配置](examples/woodland/project.json)、[日夜色盘与六套场景映射](examples/woodland/palettes/)、[瓦片](examples/woodland/tiles/)、[物件](examples/woodland/objects/)和[布局](examples/woodland/map.json)。直接运行示例即可查看原图、整盘夜景与局部枫叶三版。素材按 16 PPU 绘制，地图共 20×12 格。新项目使用自己的尺度和母盘。

```text
python "<技能目录>/examples/woodland/scene.py" --out demo/woodland
python "<工具>" draw "<技能目录>/examples/woodland/objects/oak.pixelspec.json" --project "<技能目录>/examples/woodland" --material leaves=maple --out demo/oak
```

整盘换色给 `draw` 和 `verify` 传入相同的 `--palette`。局部换色给 `draw` 传入 `--material 原材质=新材质`。先核对 [换色规则](references/workflow.zh-CN.md#换色)，再对照原寸图、未改区域与透明度。场景拼装时先连铺地面检查转角，再按各物件 `anchor_px` 与遮挡顺序叠放。

## 在新项目试画多个主题

在空项目中运行下列命令。随附的[宝箱示例](examples/chest.pixelspec.json)使用初始化时的示例母盘。用自己的母盘时先配置对应材质。命令中的 `--project` 默认为 `Art`。

```text
python "<工具>" init --ppu 16 --tile-size 16 16 --theme tower --theme harbor
python "<工具>" check
python "<工具>" draw "<技能目录>/examples/chest.pixelspec.json" --theme tower --theme harbor --out Art/out/chest-01
```

两个主题最初都继承公共材质。试画前可将[冷色木材示例](examples/wood.json)复制到 `Art/themes/harbor/materials/wood.json`，再画就能同时看到两种木材和两种包角。每次用新的输出目录，打开 `preview-x1.png` 和 `preview-x4.png`，按 `report.json` 对应到每行的源稿。
