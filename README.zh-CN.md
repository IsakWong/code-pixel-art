# code-pixel-art

[English](README.md) · **简体中文**　｜　[在线演示](https://isakwong.github.io/code-pixel-art/) · [核心概念](#核心概念) · [安装 Skill](#安装-skill) · [画第一个宝箱](#画第一个宝箱) · [用参考图画精灵](#用参考图画精灵) · [PPU 与色盘](#ppu-与色盘)

**pixel-art** 是一款适用于 Codex 和 Claude Code 的像素美术 Skill。你可以用文字描述想要的精灵、瓦片、场景或动画，也可以上传参考图，指定要借鉴的造型和画风。Agent 会按项目的像素密度和色盘绘制，导出分层 Aseprite 源稿和透明 PNG。

## 效果演示

点击场景图进入交互预览。按住空格查看原始像素，松开恢复光影。下方的精灵都可以单独导出和换色。

<table>
<tr>
<th width="50%">

**[夜猫街](https://isakwong.github.io/code-pixel-art/#neonroof)** · [512 × 288 底稿](pixel-art/examples/neonroof/preview/moon/scene.png) · [三套配色](pixel-art/examples/neonroof/preview/compare.png)

</th>
<th width="50%">

**[蓝藻钟乳洞](https://isakwong.github.io/code-pixel-art/#grotto)** · [384 × 216 底稿](pixel-art/examples/grotto/preview/scene.png) · [放大看 16 色](pixel-art/examples/grotto/preview/scene-x3.png)

</th>
</tr>
<tr>
<td width="50%" valign="top">

[![月下电车穿过街巷，唱片店和面馆的霓虹倒映在河面](pixel-art/examples/neonroof/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#neonroof)

![夜猫街拆分出的持伞人、两只猫、贩卖机、灯笼等 12 个精灵](pixel-art/examples/neonroof/preview/objects-x3.png)

[12 个精灵](pixel-art/examples/neonroof/objects/) · [透明图集](pixel-art/examples/neonroof/preview/moon/objects.png) · [切片与锚点](pixel-art/examples/neonroof/preview/atlas.json)

两只猫在 48 × 48 的格子里共用锚点 `(24, 46)`，互换时脚下的位置不变。

</td>
<td width="50%" valign="top">

[![发光伞藻和黄铜矿灯照亮瀑布两侧的栈台，水面映出绞盘](pixel-art/examples/grotto/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#grotto)

![洞中可独立摆放的伞藻、矿灯、绞盘、浮标、栈台和岩沿瓦片](pixel-art/examples/grotto/preview/sprites-x3.png)

[17 个物件](pixel-art/examples/grotto/objects/) · [3 块岩沿瓦片](pixel-art/examples/grotto/tiles/) · [水面遮罩](pixel-art/examples/grotto/preview/water.png)

</td>
</tr>
</table>

还可以体验[屋顶种子铺](https://isakwong.github.io/code-pixel-art/#seedshop)的等距窗光和[林溪小屋](https://isakwong.github.io/code-pixel-art/#woodland)的日夜换色。[离线预览与示例源码](#离线预览与示例源码)

## 核心概念

同一只木宝箱，在高塔里用暖棕木，在港口换成冷蓝木。两版共用一份[宝箱图稿](pixel-art/examples/chest.pixelspec.json)，大小、造型和锁扣动画都保持一致。

| 概念 | 在宝箱示例中怎么用 |
| --- | --- |
| **项目色盘（母盘）** | 整个项目共用的基础色表。示例母盘有 16 种颜色，供木材、黄铜、玉石和板岩取色。 |
| **材质色盘** | 定义一种材料在不同明暗下的颜色。木材有遮蔽、阴影、本色和受光四级。箱板用 `@wood.base` 引用木材本色。 |
| **PPU（Pixels Per Unit）** | 一个世界单位对应多少原图像素。在 16 PPU 下，16 × 16 像素的宝箱画布正好占 1 × 1 个世界单位。 |
| **主题** | 一组场景共用的美术规则。主题默认继承项目配色，也可以单独指定母盘或材质。港口主题只替换木材，所有引用这套木材的物件重新绘制时都会换色。 |
| **变体** | 单件素材的配色选择。宝箱可以用黄铜或玉石包角，切换包角不会影响同场景的其他物件。 |

## 安装 Skill

在 **游戏项目根目录**打开终端，按使用的工具选一组命令。准备好 Python 3.10+、Git 和 Node.js 22.20+。Node.js 只用于运行 [Skills CLI](https://github.com/vercel-labs/skills)，绘图由本地 Python 完成，无需安装 Aseprite 或游戏引擎。

### Codex

```sh
npx skills@latest add IsakWong/code-pixel-art --skill pixel-art -a codex -y
python -m pip install -r .agents/skills/pixel-art/requirements.txt
```

### Claude Code

```sh
npx skills@latest add IsakWong/code-pixel-art --skill pixel-art -a claude-code -y
python -m pip install -r .claude/skills/pixel-art/requirements.txt
```

运行 `npx skills@latest list`，确认列表中有 `pixel-art`。在项目里新开一次对话即可使用。以后可用 `npx skills@latest update pixel-art -p` 更新当前项目的 Skill。

<details>
<summary>不使用 Node.js 时，通过 Codex 对话安装或手动复制</summary>

**Codex 用户级安装**　在 Codex 对话框发送下面这条指令。

```text
$skill-installer install https://github.com/IsakWong/code-pixel-art/tree/main/pixel-art
```

**手动安装**　[下载 ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip) 并解压。将完整的 [pixel-art](pixel-art/) 文件夹复制到项目的 `.agents/skills/`（Codex）或 `.claude/skills/`（Claude Code），保留 `vendor/` 及许可文件。

两种方式都需要在安装后的 `pixel-art/` 目录运行 `python -m pip install -r requirements.txt`。绘制时使用同一个 Python 环境。Codex 用户级安装的默认位置为 `~/.codex/skills/pixel-art/`。

</details>

## 画第一个宝箱

下面三段话依次发给 **Codex**。使用 **Claude Code** 时，把每段开头的 `$pixel-art` 换成 `/pixel-art`。中英文共用同一个 Skill。

### 1. 初始化项目

```text
$pixel-art 在空的 Art 目录初始化一个俯视角项目。
设为 16 PPU，每格 16×16 像素。使用示例母盘，创建 tower 和 harbor 两个主题。
检查配置，告诉我有哪些材质可用。
```

在 16 PPU 下，16 × 16 像素的瓦片正好占 1 × 1 个世界单位。初始化会生成 `Art/project.json`、一套 16 色母盘，以及木材、黄铜、玉石和板岩四套材质色盘。两个主题起初共用这些颜色。

**已有项目**可以跳过初始化，直接让 Skill 检查现有的 `Art/project.json`，沿用项目的 PPU、主题和色盘。

### 2. 画出带动画的宝箱

```text
$pixel-art 把技能自带的 examples/chest.pixelspec.json 复制到 Art/drafts/。
使用 tower 主题，只画 brass 变体。保留锁扣闪光的 Idle 循环。
将分层源稿、透明 PNG 和预览图输出到 Art/out/chest/。
```

[宝箱的 PixelSpec](pixel-art/examples/chest.pixelspec.json) 用 JSON 记录像素、图层、材质引用和帧时长。打开 `Art/out/chest/preview-x4.png` 就能看到并排的三帧。打开 `Art/out/chest/tower/01/`，其中的 `source.aseprite` 保留箱体、包角和锁扣三个图层，`001.png` 到 `003.png` 是原寸透明帧。

### 3. 只换木材颜色

```text
$pixel-art 把技能自带的 examples/wood.json 复制到 Art/themes/harbor/materials/wood.json。
用刚才的宝箱和 brass 变体，依次渲染 tower、harbor，输出到 Art/out/compare/。
对比两版，检查黄铜包角、锚点和帧时长是否保持一致。
```

![宝箱换色实测，上排是暖棕木，下排是冷蓝木，中间一帧的锁扣闪光](docs/chest-themes.png)

`Art/out/compare/preview-x4.png` 的上排是 `tower` 的暖棕木，下排是 `harbor` 的冷蓝木。两排锁扣都在第二帧闪光。每次重画请用新的输出目录，方便保留上次的结果。

想画自己的素材，可以直接描述尺寸、材质和动作。

```text
$pixel-art 给 tower 画一盏 16×24 像素的手提灯，沿用宝箱的黄铜色。
把提手、灯框和火芯分层，只让火芯闪动。给我原寸预览和分层源稿。
```

## 用参考图画精灵

把参考图附在对话里，或把图片放进 `Art/references/` 并告诉 Agent 文件名。说明每张图要参考哪些细节，以及哪些地方要沿用项目规范。下面用宝箱教程里的两个主题演示。在 Claude Code 中，把 `$pixel-art` 换成 `/pixel-art`。

### 单张参考图，延续项目画风

上传一张项目里已经定稿的道具图，让 Agent 为同一场景设计新物件。

```text
$pixel-art 参考我上传的道具图，给 tower 画一盏 16×24 像素的黄铜手提灯。
沿用图里的俯视角度、描边粗细和受光方向，用项目的黄铜材质画灯框。
把新灯和原道具并排放在同一片地面上，给我 1× 原寸对照和 4× 最近邻放大图。
另存分层 Aseprite 和透明 PNG。
```

### 多张参考图，组合不同风格

例如，上传一张水母照片和一张复古铜灯图。前者决定剪影，后者决定结构和金属质感。

```text
$pixel-art 为 harbor 设计一盏 16×24 像素的水母提灯，按 16 PPU 绘制。
参考图一的伞盖轮廓做灯罩，把触须简化成三条短流苏。
参考图二的黄铜提环、铆钉和窄高光，用 brass 画骨架、jade 画灯芯。
视角和用色以 harbor 为准。先给我看 1× 剪影，再分层画出提环、灯罩、灯芯和流苏。
交付 PixelSpec、分层 Aseprite、透明 PNG 和 4× 放大图。
```

## PPU 与色盘

### 一格到底有多大

**PPU（Pixels Per Unit）** 表示一个游戏世界单位对应的原图像素数。世界尺寸等于原图像素数除以 PPU。

| 项目设置 | 一块 16 × 16 像素的地砖 | 一盏 16 × 24 像素的灯 |
| --- | --- | --- |
| 16 PPU | 1 × 1 个世界单位 | 1 × 1.5 个世界单位 |
| 32 PPU | 0.5 × 0.5 个世界单位 | 0.5 × 0.75 个世界单位 |

**瓦片尺寸**定义一格用多少像素，物件可以高出一格。灯的底部用**锚点**对齐地面。预览放大 4 倍只方便看细节，导入引擎时仍要核对原图的 PPU 和缩放。

### 木头为什么能单独换色

`tower` 使用项目共用的 `Art/materials/wood.json`，`harbor` 用主题目录里的 [wood.json](pixel-art/examples/wood.json) 覆盖它。绘制时，工具根据所选主题为同一份图稿取色。

| 木材色阶 | 图稿中的引用 | 高塔 `tower` | 港口 `harbor` |
| --- | --- | --- | --- |
| 遮蔽 | `@wood.occlusion` | `#24140C` | `#101622` |
| 阴影 | `@wood.shadow` | `#5A321E` | `#283755` |
| 本色 | `@wood.base` | `#905030` | `#405888` |
| 受光 | `@wood.highlight` | `#C66E42` | `#5879BB` |

包角的本色取自 `@brass.base` 或 `@jade.base`，所以改木材时包角保持原色。

### 选择和替换色盘

用[夜猫街](https://isakwong.github.io/code-pixel-art/#neonroof)试色时，先关闭「城市光影」，再切换「色盘」。下图左列是夜猫街，右列是天台黑猫。每列从上到下只换色盘，精灵、布局和锚点都不变。

[![左列是夜猫街，右列是天台黑猫。三排从上到下依次为蓝月深夜、紫红霓虹和杏色清晨](pixel-art/examples/neonroof/preview/compare.png)](https://isakwong.github.io/code-pixel-art/#neonroof)

| 位置 | 色盘 | 天空本色 `@sky.base` | 画面变化 |
| --- | --- | --- | --- |
| 上排 | [蓝月深夜](pixel-art/examples/neonroof/palettes/moon.gpl) | `#1A1D4B` | 深蓝夜空衬出冷白月光和面馆的暖灯。 |
| 中排 | [紫红霓虹](pixel-art/examples/neonroof/palettes/pulse.gpl) | `#551060` | 天际线转为洋红，青色招牌更醒目。 |
| 下排 | [杏色清晨](pixel-art/examples/neonroof/palettes/dawn.gpl) | `#CFA99E` | 天空转为浅杏色，屋顶和街巷的暗部变亮。 |

**整盘换色**按色位顺序一一映射。夜猫街以 `moon.gpl` 为母盘，三套色盘的 65 个色位用途一致。比如[天空图稿](pixel-art/examples/neonroof/scenery/horizon.pixelspec.json)始终引用 `@sky.base`，切换色盘后就会取到表中对应的颜色。自制换色盘时，保持色位数量和顺序不变。

**新建项目**时可从[色盘目录](pixel-art/palettes/README.zh-CN.md)挑选母盘。目录收录了示例配色、9 套 Paleto 的 CC0 原盘和 41 个外部来源链接。初始化时指定自己的 GIMP Palette 文件，工具会将它连同注释复制到 `Art/palettes/world-master.gpl`。要画示例宝箱，请让 Skill 从新母盘里为 `wood`、`brass` 和 `jade` 各配一套材质色盘。

## 离线预览与示例源码

[打开在线预览](https://isakwong.github.io/code-pixel-art/)或[下载 ZIP](https://github.com/IsakWong/code-pixel-art/archive/refs/heads/main.zip)，解压后双击 [pixel-art/viewer/index.html](pixel-art/viewer/index.html)。预览页自带 Three.js 和场景数据，无需本地服务器。

- **检查精灵**　拖入边长不超过 2048 像素的 PNG，切换地面、透明或灰底，分别调节方向投影与接触阴影（AO）。文件留在浏览器本地。
- **导出预览**　PNG 保留当前背景和光影，隐藏网格与界面。严格限色时使用无光影底稿。单件透明帧从 Skill 的绘制目录获取。

<details>
<summary>夜猫街与蓝藻钟乳洞 · 查看布局、遮挡和光影</summary>

[夜猫街](https://isakwong.github.io/code-pixel-art/#neonroof)和[天台黑猫](pixel-art/examples/neonroof/preview/moon/roof.png)共用[提示词与布局文件](pixel-art/examples/neonroof/map.json)。在「色盘」里切换蓝月深夜、紫红霓虹和杏色清晨。[三套 GPL](pixel-art/examples/neonroof/palettes/) 共用 65 个色位。关闭「城市光影」可导出原色图。

[蓝藻钟乳洞](https://isakwong.github.io/code-pixel-art/#grotto)的[绞盘](pixel-art/examples/grotto/objects/spindle.pixelspec.json)只画了一次。预览页用水面遮罩生成倒影，按[摆放顺序](pixel-art/examples/grotto/map.json)让浮标和石柱挡住水面。切到「精灵」并选择「浅潭」可单独观察倒影。[查看五列精灵图](pixel-art/examples/grotto/preview/objects-x3.png)

</details>

<details>
<summary>屋顶种子铺 · 2∶1 等距场景与 29 件素材</summary>

[![温室窗光穿过垂藤，落在育苗架和玻璃罩旁的杉木桌面](pixel-art/examples/seedshop/preview/effect-x3.png)](https://isakwong.github.io/code-pixel-art/#seedshop)

![种子铺拆出的木桌、育苗架、抽屉柜、种子袋、玻璃罩、地板和招牌](pixel-art/examples/seedshop/preview/objects-x3.png)

[448 × 352 底稿](pixel-art/examples/seedshop/preview/scene.png) · [透明图集](pixel-art/examples/seedshop/preview/objects.png) · [切片与锚点](pixel-art/examples/seedshop/preview/atlas.json) · [布局](pixel-art/examples/seedshop/map.json)

场景使用 32 PPU，三种 64 × 32 的菱形瓦片铺成 6 × 6 格地板。打开网格看斜轴，再调节光源方位和投影长度，观察窗光如何从地板移到桌面和柜顶。

</details>

<details>
<summary>林溪小屋 · 俯视地图、瓦片与物件摆放</summary>

[![木桥横跨溪流，砂土小路通往林间红瓦屋](pixel-art/examples/woodland/preview/scene-x4.png)](https://isakwong.github.io/code-pixel-art/#woodland)

**19 个精灵和 3 组地形瓦片** · [物件源文件](pixel-art/examples/woodland/objects/) · [瓦片源文件](pixel-art/examples/woodland/tiles/)

![小屋、树木、路牌、栅栏、木桥和草地、小路、河岸瓦片](pixel-art/examples/woodland/preview/sprites-x3.png)

预览页可以单独查看上面的 22 件素材。[原寸场景](pixel-art/examples/woodland/preview/scene.png)另用两份阴影。地图以 16 × 16 像素为一格，共 20 × 12 格。

在[布局](pixel-art/examples/woodland/map.json)的 `ground` 中，`.` 是草地、`+` 是小路、`~` 是水面。[拼装脚本](pixel-art/examples/woodland/scene.py)根据四角选择过渡瓦片。`objects` 使用从左上角起算的像素锚点，按锚点高度排序。可对照[小屋](pixel-art/examples/woodland/objects/cottage.pixelspec.json)、[木桥](pixel-art/examples/woodland/objects/bridge.pixelspec.json)和[橡树](pixel-art/examples/woodland/objects/oak.pixelspec.json)。

[![左侧是整盘换色的夜景，右侧是橡树、榛树和灌木换成秋色的白昼](pixel-art/examples/woodland/preview/swaps.png)](https://isakwong.github.io/code-pixel-art/#woodland)

左图把[日间盘](pixel-art/examples/woodland/palettes/day.gpl)的 55 个色位逐一映射到[夜景盘](pixel-art/examples/woodland/palettes/night.gpl)。右图用 `leaves=maple` 只替换橡树、榛树和灌木的叶色，[樱花树](pixel-art/examples/woodland/objects/cherry.pixelspec.json)、松针、河水、睡莲和屋顶保持原色。按材质换色需要保留 PixelSpec，展平的 PNG 已经没有材质名称。

在[日夜色盘](pixel-art/examples/woodland/palettes/)之外，还可用「近似换色」按 RGB 距离试色。下载原寸的[夜景](pixel-art/examples/woodland/preview/night.png)和[枫叶版](pixel-art/examples/woodland/preview/maple.png)。

</details>

<details>
<summary>命令行复现场景、导出单件素材与运行测试</summary>

从下载或克隆的仓库根目录运行。安装依赖后任选一条场景命令，每次使用新的输出目录。

```sh
python -m pip install -r pixel-art/requirements.txt
python pixel-art/examples/neonroof/scene.py --out demo/neonroof
python pixel-art/examples/grotto/scene.py --out demo/grotto
python pixel-art/examples/seedshop/scene.py --out demo/seedshop
python pixel-art/examples/woodland/scene.py --out demo/woodland
```

单件目录中都有透明图 `001.png` 和分层源稿 `source.aseprite`。下列路径相对于各自的输出目录。

| 场景 | 整景或对照图 | 单件目录 |
| --- | --- | --- |
| 夜猫街 | `sources/moon/scene.aseprite`、`sources/moon/roof.aseprite` | 黑猫 `sources/moon/cat/city/01/` |
| 蓝藻钟乳洞 | `scene.png`、`water.png` | 绞盘 `sources/spindle/cavern/01/` |
| 屋顶种子铺 | `sources/scene.aseprite` | 育苗架 `sources/rack/solarium/01/` |
| 林溪小屋 | `day/scene-x4.png`、`swaps.png` | 小屋 `day/cottage/forest/01/` |

下面两条命令分别演示按材质换色和整盘换色。

```sh
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/oak.pixelspec.json --project pixel-art/examples/woodland --material leaves=maple --out demo/oak
python pixel-art/scripts/pixel_art.py draw pixel-art/examples/woodland/objects/cottage.pixelspec.json --project pixel-art/examples/woodland --palette pixel-art/examples/woodland/palettes/night.gpl --out demo/cottage
```

修改示例后运行 `python pixel-art/viewer/pack.py` 更新离线预览数据。运行 `python -m unittest discover -s pixel-art/tests` 检查工具。

</details>

## 参考文档

[中文 Skill 说明](pixel-art/SKILL.zh-CN.md) · [项目与材质](pixel-art/references/project.zh-CN.md) · [绘制与评审](pixel-art/references/art.zh-CN.md) · [PixelSpec 与命令](pixel-art/references/workflow.zh-CN.md) · [预览界面](pixel-art/viewer/preview.png)

默认入口 [SKILL.md](pixel-art/SKILL.md) 会把中文请求引导至中文说明。如需让 Codex 的技能选择器显示中文，在安装副本中用 [openai.zh-CN.yaml](pixel-art/agents/openai.zh-CN.yaml) 的内容替换 [openai.yaml](pixel-art/agents/openai.yaml)。

## 来源与许可

自研代码和文档文字采用 [MIT 许可](LICENSE)。原创示例、图片和色盘由作者保留版权，可随工具体验、试改、换色和导出。用于其他项目、对外分发或销售需另行授权。详见[素材使用范围与第三方许可](pixel-art/NOTICE.txt)。

- 绘制核心 codeart2d 来自 [Agent Sprite Forge v0.7.0](https://github.com/0x0funky/agent-sprite-forge/tree/v0.7.0/skills/codeart2d)，见[来源说明](pixel-art/vendor/codeart2d/ORIGIN)和 [MIT 许可](pixel-art/vendor/codeart2d/LICENSE)。
- 预览使用 [Three.js r180](pixel-art/vendor/three/ORIGIN)，见 [MIT 许可](pixel-art/vendor/three/LICENSE)。
- 屋顶种子铺使用原创色盘[温室晨光](pixel-art/examples/seedshop/palettes/solarium.gpl)。蓝藻钟乳洞使用 Paleto 的 [Underwater Ruins](https://lospec.com/palette-list/underwater-ruins)，林溪夜景使用了部分 [Deep Sea](https://lospec.com/palette-list/deep-sea) 颜色。随附的 9 套 Paleto 原盘均由作者标明 CC0。
- 预览中的「外部色盘」只列出[原始来源](pixel-art/palettes/README.zh-CN.md#外部色盘来源)，使用前请查阅各自的条款。
