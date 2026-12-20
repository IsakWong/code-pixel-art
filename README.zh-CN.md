# code-pixel-art

[English](README.md) · **简体中文**

用 `$pixel-art` 绘制像素场景、精灵和逐帧动画。从同一份 PixelSpec 生成分层 Aseprite 源稿、透明 PNG 和检查报告，换色时保留图层、帧与锚点。

**[在线预览夜猫街](https://isakwong.github.io/code-pixel-art/#neonroof)** · **[在线预览蓝藻钟乳洞](https://isakwong.github.io/code-pixel-art/#grotto)** · [下载 ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip) · [50 套色盘](pixel-art/palettes/README.zh-CN.md) · [中文技能说明](pixel-art/SKILL.zh-CN.md)

## [夜猫街](https://isakwong.github.io/code-pixel-art/#neonroof)

[![夜猫街，月下电车穿过唱片店和面馆之间的楼隙，霓虹倒映在河面上。点击打开交互预览](pixel-art/examples/neonroof/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#neonroof)

在「色盘」里切换[蓝月深夜、紫红霓虹和杏色清晨](pixel-art/examples/neonroof/preview/compare.png)，看同一扇橱窗在三套配色里如何变化。打开「城市光影」调节霓虹和窗灯，观察招牌呼吸与水面微动。**按住空格看底稿，松开恢复光影。**

「天台黑猫」是素材栏中的另一幅近景。两幅横版场景均为 512×288、16 PPU，各自的[提示词和布局](pixel-art/examples/neonroof/map.json)保持固定，[三份 GPL 色盘](pixel-art/examples/neonroof/palettes/)共用 65 个材质色位。透明图集为 6 列 2 行，每格 48×48。

[打开街景预览](https://isakwong.github.io/code-pixel-art/#neonroof) · [原寸底稿](pixel-art/examples/neonroof/preview/moon/scene.png) · [12 件精灵](pixel-art/examples/neonroof/preview/objects-x3.png) · [透明图集](pixel-art/examples/neonroof/preview/moon/objects.png) · [切片与锚点](pixel-art/examples/neonroof/preview/atlas.json)

## [蓝藻钟乳洞](https://isakwong.github.io/code-pixel-art/#grotto)

[![蓝藻钟乳洞，发光伞藻与黄铜矿灯照亮瀑布两侧的栈台，水面映出绞盘。点击打开交互预览](pixel-art/examples/grotto/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#grotto)

先关掉「水波动画」，再分别开关「局部发光」和「水面倒影」。留意矿灯下方的亮线，以及浮标和石柱怎样遮住倒影。切到「精灵」，选择「浅潭」可以单独看一株伞藻的倒影。

这幅横版场景为 384×216、16 PPU，使用 8×8 岩沿瓦片和 Paleto 的 [Underwater Ruins](https://lospec.com/palette-list/underwater-ruins) 16 色盘（CC0）。[摆放表](pixel-art/examples/grotto/map.json)决定遮挡顺序，[水面遮罩](pixel-art/examples/grotto/preview/water.png)限定倒影范围。光影会产生混合色，严格限色时请取用[原寸底稿](pixel-art/examples/grotto/preview/scene.png)。

[打开洞穴预览](https://isakwong.github.io/code-pixel-art/#grotto) · [放大查看 16 色底稿](pixel-art/examples/grotto/preview/scene-x3.png) · [20 份物件与瓦片](pixel-art/examples/grotto/preview/objects-x3.png) · [水面遮罩](pixel-art/examples/grotto/preview/water.png)

## 使用预览页

点上方任一场景图即可进入 [Three.js 预览页](https://isakwong.github.io/code-pixel-art/)。离线使用时，[下载 ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip) 并解压，双击 [pixel-art/viewer/index.html](pixel-art/viewer/index.html)。页面自带 Three.js 和范例数据，无需安装 Node 或启动服务器。

- **看原图**　按住空格或「按住对比」可暂时隐藏光影。刚调过参数时，先点一下画布再按空格。导出夜猫街的原色 PNG 时先关闭「城市光影」。未启用 WebGL 2 时，街景显示底稿。
- **试精灵**　拖入边长不超过 2048 px 的 PNG。文件在浏览器本地处理。可以切换地面、透明或灰底，分别调整方向投影和接触 AO。
- **导出**　PNG 保留画布原生分辨率、当前背景和光影，隐藏网格与界面。单件画布预留了投影空间。接入游戏后还需检查实际的灯光与排序。

[查看预览界面](pixel-art/viewer/preview.png) · [浏览色盘与来源](pixel-art/palettes/README.zh-CN.md)

## 更多场景

[鲸跃港](https://isakwong.github.io/code-pixel-art/#whaleport) · [屋顶种子铺](https://isakwong.github.io/code-pixel-art/#seedshop) · [林溪小屋](https://isakwong.github.io/code-pixel-art/#woodland)

<details>
<summary>鲸跃港 · 同一布局，八套色盘，40 件精灵</summary>

[打开鲸跃港](https://isakwong.github.io/code-pixel-art/#whaleport) 或在预览页下方的「素材库」选择「鲸跃港 · 横版 2D」。主场景为 [384×216 原图](pixel-art/examples/whaleport/preview/coral/scene.png)，按 16 PPU 绘制。[共同提示词和布局](pixel-art/examples/whaleport/map.json)确定了鲸、灯塔、栈桥和小艇的位置。八版共用一组 PixelSpec，只改变材质色位对应的 RGB。

![珊瑚夕照、晴昼碧海、樱粉薄雾和霓虹夜航，每版均为 64 色](pixel-art/examples/whaleport/preview/full.png)

![PICO-8 街机、朱墨版画、琥珀暮色和四色掌机，依次使用 16、12、8、4 色](pixel-art/examples/whaleport/preview/limited.png)

试着在右侧「色盘」切换 01 至 08，观察鲸腹与日轮的分界、拱门的远近和栈桥上的水手猫。[八份 GPL](pixel-art/examples/whaleport/palettes/) 都有 64 行，限色版把多个色位合到同一种颜色。05 使用 [PICO-8 原盘](pixel-art/palettes/classic/pico-8.gpl) 的 16 色，其余七套为本例配制。

![航海用品、行旅物资、鱼市货物、岸边摆件与港口居民，共 40 格](pixel-art/examples/whaleport/preview/objects-x4.png)

- [原寸透明图集](pixel-art/examples/whaleport/preview/coral/objects.png) 为 256×160，8 列 5 行，每格 32×32。八版共用[切片表](pixel-art/examples/whaleport/preview/atlas.json)。`rect` 从左上角记录 x、y、宽、高，`anchor_px` 是格内坐标。上图的底色仅用于展示。
- [八张局部范例](pixel-art/examples/whaleport/preview/studies.png)展示不同摆法。[精灵换色对照](pixel-art/examples/whaleport/preview/samples.png)从上到下对应 01 至 08。修改[物件](pixel-art/examples/whaleport/objects/)和[场景部件](pixel-art/examples/whaleport/scenery/)后，按摆放表从后往前叠放。

</details>

<details>
<summary>屋顶种子铺 · 2∶1 等距场景，29 件素材</summary>

**[在 Three.js 中打开种子铺](https://isakwong.github.io/code-pixel-art/#seedshop)** · [原色底稿](pixel-art/examples/seedshop/preview/scene.png) · [物件一览](pixel-art/examples/seedshop/preview/objects-x3.png) · [透明图集](pixel-art/examples/seedshop/preview/objects.png) · [切片表](pixel-art/examples/seedshop/preview/atlas.json)

![温室窗光穿过垂藤，落在育苗架和玻璃罩旁的杉木桌面](pixel-art/examples/seedshop/preview/effect-x3.png)

场景为 448×352 像素，32 PPU。6×6 格木地板由三种 64×32 菱形瓦片铺成。底稿使用 PineappleOnPizza 的 [Pear36](https://lospec.com/palette-list/pear36) 色盘。打开网格看地板的斜轴，再切到「图集」核对 29 件素材各自的边界。

在「方向投影」中调整光源方位和投影长度，观察左窗的光斑如何从木地板移到桌面和柜顶。单独关闭「温室窗光」「方向投影」或「接触 AO」就能检查各自的影响。按住空格可查看当前配色的无光影底稿。没有 WebGL 2 时，Canvas 2D 保留窗格投光、投影和接触 AO，省略光束散射。

</details>

<details>
<summary>林溪小屋 · 俯视瓦片、日夜换色与局部换色</summary>

![林溪小屋，木桥横跨溪流，砂土小路通往林间红瓦屋](pixel-art/examples/woodland/preview/scene-x4.png)

[林溪小屋](https://isakwong.github.io/code-pixel-art/#woodland)用 16×16 瓦片、20 份物件与装饰稿拼成 20×12 格地图。点击查看 [320×192 原图](pixel-art/examples/woodland/preview/scene.png)、[瓦片图集](pixel-art/examples/woodland/tiles/)、[地图物件](pixel-art/examples/woodland/objects/)和[摆放数据](pixel-art/examples/woodland/map.json)。

![左侧整盘切换为夜景，右侧只把阔叶树和灌木换成秋色](pixel-art/examples/woodland/preview/swaps.png)

左图用 [夜景 GPL](pixel-art/examples/woodland/palettes/night.gpl) 按色位替换整套 55 色，窗户亮起暖光。右图只替换 `leaves=maple`，松针、河水、睡莲和屋顶保持原色。下载原寸 [夜景](pixel-art/examples/woodland/preview/night.png) 或 [枫叶版](pixel-art/examples/woodland/preview/maple.png)。

[色盘目录](pixel-art/palettes/README.zh-CN.md) 收录了 Lospec 和 Aseprite 的 50 套原盘。林溪示例额外为 ENDESGA 32、AAP-64、Apollo、Lospec500、Resurrect 64 和 Sweetie 16 整理了 55 个对应色位。林溪下拉列表中的「映射」可以用同名的[场景 GPL](pixel-art/examples/woodland/palettes/) 复现。「近似换色」按 RGB 距离选色，适合快速挑选风格。外部 PNG 只有成品颜色，无法识别材质。

</details>

## 从源码生成场景

在仓库根目录使用 Python 3.10+，安装 Pillow 和 NumPy 后，任选一条场景命令运行。每次使用新的输出目录。无需安装游戏引擎或 Aseprite。

```sh
python -m pip install -r pixel-art/requirements.txt
python pixel-art/examples/neonroof/scene.py --out demo/neonroof
python pixel-art/examples/grotto/scene.py --out demo/grotto
python pixel-art/examples/woodland/scene.py --out demo/woodland
python pixel-art/examples/whaleport/scene.py --out demo/whaleport
python pixel-art/examples/seedshop/scene.py --out demo/seedshop
```

- **夜猫街**　底图、图集和配色对照在 `demo/neonroof/preview/`。整景源稿在 `demo/neonroof/sources/<色盘名>/` 下的 `scene.aseprite` 和 `roof.aseprite`。单件也保留内部图层，例如 `demo/neonroof/sources/moon/cat/city/01/source.aseprite`。
- **蓝藻钟乳洞**　底图和水面遮罩是 `demo/grotto/scene.png` 和 `demo/grotto/water.png`。分层源稿在 `demo/grotto/sources/<素材名>/cavern/01/source.aseprite`。

<details>
<summary>其他场景的输出目录、地图编辑和换色命令</summary>

屋顶种子铺的可编辑整景在 `demo/seedshop/sources/scene.aseprite`，独立源稿在 `demo/seedshop/sources/<素材名>/solarium/01/source.aseprite`。编辑[摆放表](pixel-art/examples/seedshop/map.json)后重新生成，可同时更新图集、窗格遮罩与各表面的受光高度。

鲸跃港的场景、图集和切片表在 `demo/whaleport/preview/`，每套色盘的八张小场景在 `studies/<色盘名>/`。分层源稿、单件 PNG 和报告保存在 `sources/<色盘名>/<素材名>/`，例如 `sources/neon/cat/harbor/01/source.aseprite`。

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
