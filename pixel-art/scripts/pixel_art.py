"""code-pixel-art 的统一命令入口。"""

import argparse
import json
import sys
from pathlib import Path

from pixelartkit.asefile import AseFormatError
from pixelartkit.project import Project, SHADING, add_theme, initialize


def parser():
    cli = argparse.ArgumentParser(description="多主题像素美术制作与检查")
    commands = cli.add_subparsers(dest="command", required=True)

    def command(name, help_text):
        action = commands.add_parser(name, help=help_text)
        action.add_argument("--project", type=Path, default=Path("Art"), help="美术目录，默认 Art")
        return action

    init = command("init", "在空目录初始化美术项目")
    init.add_argument("--ppu", type=int, required=True)
    init.add_argument("--tile-size", type=int, nargs=2, metavar=("W", "H"), required=True)
    init.add_argument("--perspective", default="top-down-3/4")
    init.add_argument("--theme", action="append", help="可多次指定，默认 default")
    init.add_argument("--master", type=Path, help="已有 GPL 母盘")
    init.add_argument("--shading", choices=SHADING, default="fixed-hs")
    command("add-theme", "新增独立主题").add_argument("name")
    command("check", "读取并检查项目、主题和材质").add_argument("--theme")
    draw = command("draw", "绘制并回读分层源稿")
    draw.add_argument("spec", type=Path)
    draw.add_argument("--theme", action="append", help="指定主题，重复传入可同屏对照")
    draw.add_argument("--variants", default="all", help="all、base 或逗号分隔的变体名")
    draw.add_argument("--material", action="append", default=[], metavar="原材质=目标材质",
                      help="只替换指定材质的引用，可重复传入")
    check = command("verify", "按主题校验 PNG 或 Aseprite 的每一帧")
    check.add_argument("file", type=Path)
    check.add_argument("--theme")
    for action in (draw, check):
        action.add_argument("--palette", type=Path, help="按主题母盘色位对应的目标 GPL")
    preview = command("preview", "对照多份 PNG 或 Aseprite 原稿")
    preview.add_argument("files", nargs="+", type=Path)
    for action in (draw, preview):
        action.add_argument("--out", type=Path, required=True, help="新的输出目录")
        action.add_argument("--background", type=Path, help="按原寸平铺的背景图")
    edit = commands.add_parser("edit", help="替换指定帧的一层，另存为新的 Aseprite 文件")
    edit.add_argument("source", type=Path)
    edit.add_argument("--frame", type=int, required=True)
    edit.add_argument("--layer", required=True)
    edit.add_argument("--image", type=Path, required=True)
    edit.add_argument("--out", type=Path, required=True)
    return cli


def execute(args):
    if args.command == "init":
        return initialize(args.project, args.theme or ["default"], args.ppu, args.tile_size,
                          args.perspective, args.shading, args.master)
    if args.command != "edit":
        project = Project(args.project)
    if args.command == "add-theme":
        add_theme(project.root, args.name)
        return {"theme": args.name}
    if args.command == "check":
        if not project.themes:
            raise ValueError("未发现主题，请先 add-theme")
        details = {}
        for name in [args.theme] if args.theme else project.themes:
            theme = project.theme(name)
            details[name] = {"settings": theme.settings, "masterColors": len(theme.master),
                             "shading": theme.shading, "materials": theme.materials}
        return {"world": project.config["world"], "themes": details}

    from pixelartkit import drawing
    if args.command == "edit":
        return drawing.replace_cel(args.source, args.layer, args.frame, args.image, args.out)
    if args.command == "verify":
        return drawing.verify(args.file, project.theme(args.theme, args.palette))
    if args.command == "draw":
        swaps = {}
        for pair in args.material:
            old, _, new = pair.partition("=")
            if not old or not new or "=" in new or old in swaps:
                raise ValueError(f"--material 需要互不重复的 原材质=目标材质，收到 {pair!r}")
            swaps[old] = new
        return drawing.draw(project, args.spec, args.theme, args.variants, args.out, args.background,
                            palette_file=args.palette, materials=swaps)
    with drawing.output_directory(args.out) as folder:
        rows = [drawing.read_frames(path)[0] for path in args.files]
        drawing.sheet(rows, folder, project.scale, args.background)
    return {"output": str(args.out), "rows": len(rows)}


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result = execute(args)
    except ImportError as error:
        print(f"缺少依赖，请安装技能内的 requirements.txt。{error}", file=sys.stderr)
        return 2
    except (ValueError, OSError, AseFormatError, KeyError, TypeError) as error:
        print(f"操作失败，{error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
