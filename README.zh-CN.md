# code-pixel-art

[English](README.md) · **简体中文**

`$pixel-art` 把 PixelSpec 描述的场景、精灵和逐帧动画导出为分层 Aseprite 源稿和透明 PNG。每个精灵都能单独换色，保留图层和锚点。

**[预览夜猫街](https://isakwong.github.io/code-pixel-art/#neonroof)** · **[预览蓝藻钟乳洞](https://isakwong.github.io/code-pixel-art/#grotto)** · [下载 ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip) · [50 套色盘](pixel-art/palettes/README.zh-CN.md) · [中文技能说明](pixel-art/SKILL.zh-CN.md)

点击下方两张场景图进入交互预览。**按住空格看底稿，松开恢复光影。**

## [夜猫街](https://isakwong.github.io/code-pixel-art/#neonroof)

[![夜猫街，月下电车穿过唱片店与面馆之间的楼隙，霓虹倒映在河面上](pixel-art/examples/neonroof/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#neonroof)

**12 个精灵** · 6 列 2 行，每格 48 × 48 像素 · [透明图集](pixel-art/examples/neonroof/preview/moon/objects.png) · [切片与锚点](pixel-art/examples/neonroof/preview/atlas.json) · [精灵源文件](pixel-art/examples/neonroof/objects/)

![夜猫街和天台黑猫的精灵拆分图。上排是持伞人、黑猫、小猫、贩卖机、花槽和菜单板，下排是空调外机、灯笼、盆栽、道口信号、分类桶和汽水筐](pixel-art/examples/neonroof/preview/objects-x3.png)

第一排的[天台黑猫](pixel-art/examples/neonroof/preview/moon/roof.png)和面馆门口的[小猫](pixel-art/examples/neonroof/objects/kitten.pixelspec.json)共用格内锚点 `(24, 46)`，替换精灵时可以沿用同一组摆放坐标。

[512 × 288 底稿](pixel-art/examples/neonroof/preview/moon/scene.png) · 16 PPU · [三套配色对比](pixel-art/examples/neonroof/preview/compare.png) · [GPL 色盘](pixel-art/examples/neonroof/palettes/) · [提示词与布局](pixel-art/examples/neonroof/map.json)

## [蓝藻钟乳洞](https://isakwong.github.io/code-pixel-art/#grotto)

[![蓝藻钟乳洞，发光伞藻和黄铜矿灯照亮瀑布两侧的栈台，水面映出绞盘](pixel-art/examples/grotto/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#grotto)

**17 个物件和 3 块瓦片** · [物件源文件](pixel-art/examples/grotto/objects/) · [8 × 8 岩沿瓦片](pixel-art/examples/grotto/tiles/) · [五列拆分图](pixel-art/examples/grotto/preview/objects-x3.png)

![洞穴精灵拆分图。三种伞藻、钟乳石、垂藤、绞盘、矿灯、吊链、浮标、岩石、木栈台、水草和三块岩沿瓦片](pixel-art/examples/grotto/preview/sprites-x3.png)

右岸的[月轮绞盘](pixel-art/examples/grotto/objects/spindle.pixelspec.json)只画了一次。预览页用[水面遮罩](pixel-art/examples/grotto/preview/water.png)生成倒影，浮标和石柱按[摆放顺序](pixel-art/examples/grotto/map.json)遮住水面。切到「精灵」并选择「浅潭」，就能单看一件物体的倒影。

[384 × 216 底稿](pixel-art/examples/grotto/preview/scene.png) · 16 PPU · [放大查看 16 色底稿](pixel-art/examples/grotto/preview/scene-x3.png) · [Underwater Ruins 色盘](https://lospec.com/palette-list/underwater-ruins)（Paleto，CC0）

## 更多场景

[屋顶种子铺](https://isakwong.github.io/code-pixel-art/#seedshop) · [林溪小屋](https://isakwong.github.io/code-pixel-art/#woodland)

<details>
<summary>屋顶种子铺 · 2∶1 等距场景，29 件素材</summary>

**[在 Three.js 中打开种子铺](https://isakwong.github.io/code-pixel-art/#seedshop)** · [原色底稿](pixel-art/examples/seedshop/preview/scene.png)

![温室窗光穿过垂藤，落在育苗架和玻璃罩旁的杉木桌面](pixel-art/examples/seedshop/preview/effect-x3.png)

**29 件素材** · [透明图集](pixel-art/examples/seedshop/preview/objects.png) · [切片与锚点](pixel-art/examples/seedshop/preview/atlas.json)

![种子铺的拆分素材，包括木桌、育苗架、抽屉柜、种子袋、玻璃罩、盆栽、地板、雨篷和招牌](pixel-art/examples/seedshop/preview/objects-x3.png)

场景为 448×352 像素，32 PPU。6×6 格木地板由三种 64×32 菱形瓦片铺成。底稿使用 PineappleOnPizza 的 [Pear36](https://lospec.com/palette-list/pear36) 色盘。打开网格看地板的斜轴，再切到「图集」核对 29 件素材各自的边界。

在「方向投影」中调整光源方位和投影长度，观察左窗的光斑如何从木地板移到桌面和柜顶。单独关闭「温室窗光」「方向投影」或「接触 AO」就能检查各自的影响。按住空格可查看当前配色的无光影底稿。没有 WebGL 2 时，Canvas 2D 保留窗格投光、投影和接触 AO，省略光束散射。

</details>

<details>
<summary>林溪小屋 · 俯视瓦片、日夜换色与局部换色</summary>

![林溪小屋，木桥横跨溪流，砂土小路通往林间红瓦屋](pixel-art/examples/woodland/preview/scene-x4.png)

**18 个精灵和 3 组地形瓦片** · [物件源文件](pixel-art/examples/woodland/objects/) · [瓦片源文件](pixel-art/examples/woodland/tiles/)

![林溪小屋的拆分素材。上排是小屋、树木、路牌、栅栏和木桥，下排是草木、碎石、波光和草地、小路、河岸瓦片](pixel-art/examples/woodland/preview/sprites-x3.png)

[林溪小屋](https://isakwong.github.io/code-pixel-art/#woodland)用 16×16 瓦片铺成 20×12 格的地图。上图列出预览页可单独查看的 21 件素材，另有两份阴影用于合成[原寸场景](pixel-art/examples/woodland/preview/scene.png)。物件坐标见[摆放表](pixel-art/examples/woodland/map.json)。

![左侧整盘切换为夜景，右侧只把阔叶树和灌木换成秋色](pixel-art/examples/woodland/preview/swaps.png)

左图用 [夜景 GPL](pixel-art/examples/woodland/palettes/night.gpl) 按色位替换整套 55 色，窗户亮起暖光。右图只替换 `leaves=maple`，松针、河水、睡莲和屋顶保持原色。下载原寸 [夜景](pixel-art/examples/woodland/preview/night.png) 或 [枫叶版](pixel-art/examples/woodland/preview/maple.png)。

[色盘目录](pixel-art/palettes/README.zh-CN.md) 收录了 Lospec 和 Aseprite 的 50 套原盘。林溪示例额外为 ENDESGA 32、AAP-64、Apollo、Lospec500、Resurrect 64 和 Sweetie 16 整理了 55 个对应色位。林溪下拉列表中的「映射」可以用同名的[场景 GPL](pixel-art/examples/woodland/palettes/) 复现。「近似换色」按 RGB 距离选色，适合快速挑选风格。外部 PNG 只有成品颜色，无法识别材质。

</details>

## 使用预览页

[在线打开 Three.js 预览页](https://isakwong.github.io/code-pixel-art/)，或[下载 ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip) 解压后双击 [pixel-art/viewer/index.html](pixel-art/viewer/index.html)。离线版自带 Three.js 和范例数据，无需安装 Node 或启动服务器。

- **夜猫街**　在「色盘」切换蓝月深夜、紫红霓虹和杏色清晨。三个版本共用 65 个材质色位。在「城市光影」调节霓虹与窗灯，开关招牌呼吸和水面微动。
- **蓝藻钟乳洞**　暂停「水波动画」，分别开关「局部发光」和「水面倒影」。光影会产生混合色，严格限色时请使用上方的 16 色底稿。
- **看原图**　按住空格或「按住对比」可暂时隐藏光影。刚调过参数时，先点一下画布再按空格。导出夜猫街的原色 PNG 时先关闭「城市光影」。未启用 WebGL 2 时，街景显示底稿。
- **试精灵**　拖入边长不超过 2048 px 的 PNG。文件在浏览器本地处理。可以切换地面、透明或灰底，分别调整方向投影和接触 AO。
- **导出**　PNG 保留画布原生分辨率、当前背景和光影，隐藏网格与界面。单件画布预留了投影空间。接入游戏后还需检查实际的灯光与排序。

[查看预览界面](pixel-art/viewer/preview.png) · [浏览色盘与来源](pixel-art/palettes/README.zh-CN.md)

## 从源码生成场景

在仓库根目录使用 Python 3.10+，安装 Pillow 和 NumPy 后，任选一条场景命令运行。每次使用新的输出目录。无需安装游戏引擎或 Aseprite。

```sh
python -m pip install -r pixel-art/requirements.txt
python pixel-art/examples/neonroof/scene.py --out demo/neonroof
python pixel-art/examples/grotto/scene.py --out demo/grotto
python pixel-art/examples/woodland/scene.py --out demo/woodland
python pixel-art/examples/seedshop/scene.py --out demo/seedshop
```

- **夜猫街**　底图、图集和配色对照在 `demo/neonroof/preview/`。整景源稿在 `demo/neonroof/sources/<色盘名>/` 下的 `scene.aseprite` 和 `roof.aseprite`。要取蓝月深夜的黑猫，打开 `demo/neonroof/sources/moon/cat/city/01/`。
- **蓝藻钟乳洞**　底图和水面遮罩是 `demo/grotto/scene.png` 和 `demo/grotto/water.png`。要取月轮绞盘，打开 `demo/grotto/sources/spindle/cavern/01/`。

每个精灵目录都包含独立的透明图 `001.png` 和分层源稿 `source.aseprite`。将路径里的 `cat` 或 `spindle` 换成其他素材名，就能找到对应的精灵。

<details>
<summary>其他场景的输出目录、地图编辑和换色命令</summary>

屋顶种子铺的可编辑整景在 `demo/seedshop/sources/scene.aseprite`，单件精灵在 `demo/seedshop/sources/` 下各自的 `<素材名>/solarium/01/` 目录。编辑[摆放表](pixel-art/examples/seedshop/map.json)后重新生成，可同时更新图集、窗格遮罩与各表面的受光高度。

打开 `demo/woodland/day/scene-x4.png` 和 `demo/woodland/swaps.png`。三套成图在 `day`、`night`、`maple` 下。每个物件目录中都有独立 PNG、可编辑的分层源稿和报告，例如 `day/cottage/forest/01/source.aseprite`。

- 改布局时编辑 [map.json](pixel-art/examples/woodland/map.json)。`ground` 每个字符是一个格点，`.` 为草地，`+` 为小路，`~` 为水面。[拼装脚本](pixel-art/examples/woodland/scene.py)从左上角顺时针以 1、2、4、8 编码四角，选择对应的 16×16 过渡瓦片。
- 摆放物件时在 `objects` 填写锚点的原图像素坐标，左上为原点，向右、向下为正。脚本按锚点高度从后向前绘制。造型、图层和锚点见 [小屋](pixel-art/examples/woodland/objects/cottage.pixelspec.json)、[木桥](pixel-art/examples/woodland/objects/bridge.pixelspec.json)和[橡树](pixel-art/examples/woodland/objects/oak.pixelspec.json)。
- 想看单件换色时，从下面两条命令选一条。全局换色也能和局部换色组合。配置规则见[主题与材质](pixel-art/references/project.zh-CN.md)。

```sh
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/oak.pixelspec.json --project pixel-art/examples/woodland --material leaves=maple --out demo/oak
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/cottage.pixelspec.json --project pixel-art/examples/woodland --palette pixel-art/examples/woodland/palettes/night.gpl --out demo/cottage
```

</details>

修改随附的 PixelSpec、布局或 GPL 后，从仓库根目录运行 `python pixel-art/viewer/pack.py` 更新本地预览数据。在线预览由 `gh-pages` 分支发布。

## 在自己的项目中使用

将整个 [pixel-art](pixel-art/) 目录复制到 Agent 的技能目录，例如项目内的 `.codex/skills/pixel-art` 或 `.claude/skills/pixel-art`。保留其中的 `vendor/` 和许可文件。

中英文共用 `$pixel-art` 入口。默认入口是 [SKILL.md](pixel-art/SKILL.md)，处理中文请求时按[中文技能说明](pixel-art/SKILL.zh-CN.md)执行。如果希望技能选择器也显示中文，可在安装副本中用 [openai.zh-CN.yaml](pixel-art/agents/openai.zh-CN.yaml) 的内容替换 [openai.yaml](pixel-art/agents/openai.yaml)。

下例在新目录初始化一套项目配置和两个主题。

```sh
python pixel-art/scripts/pixel_art.py init --project demo/Art --ppu 16 --tile-size 16 16 --theme tower --theme harbor
python pixel-art/scripts/pixel_art.py check --project demo/Art
```

两个主题默认共用材质。将 [wood.json](pixel-art/examples/wood.json) 复制到 `demo/Art/themes/harbor/materials/wood.json`，就能用同一份[宝箱动画](pixel-art/examples/chest.pixelspec.json)对比两个主题的木材。已有项目直接读 [中文技能说明](pixel-art/SKILL.zh-CN.md) 和[绘制工作流](pixel-art/references/workflow.zh-CN.md)。

```sh
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/chest.pixelspec.json --project demo/Art --theme tower --theme harbor --out demo/chest
python -m unittest discover -s pixel-art/tests
```

## 素材与工具来源

林溪小屋的图形由随附 PixelSpec 绘制。[日间盘](pixel-art/examples/woodland/palettes/day.gpl)和[夜景盘](pixel-art/examples/woodland/palettes/night.gpl)按材质配对，分别取用 Paleto 在 Lospec 发布的 [Fantasy RPG](https://lospec.com/palette-list/fantasy-rpg) 和 [Deep Sea](https://lospec.com/palette-list/deep-sea) 中的部分颜色。作者将两套原始色盘标为 CC0。其余色阶为本场景调配。

随附的 codeart2d 源码来自 [Agent Sprite Forge v0.7.0](https://github.com/0x0funky/agent-sprite-forge/tree/v0.7.0/skills/codeart2d)，见[来源说明](pixel-art/vendor/codeart2d/ORIGIN)和 [MIT 许可](pixel-art/vendor/codeart2d/LICENSE)。

预览使用 [Three.js r180](pixel-art/vendor/three/ORIGIN)，随附 [MIT 许可](pixel-art/vendor/three/LICENSE)。第三方色盘的作者和来源见[色盘目录](pixel-art/palettes/README.zh-CN.md)，各自的授权独立于工具代码。
