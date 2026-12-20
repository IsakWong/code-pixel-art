"""在临时美术目录中验证公开工作流，无需游戏工程和外部软件。"""

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
from pixel_art import main
from pixelartkit import drawing
from pixelartkit.asefile import AseDocument
from pixelartkit.project import Project, add_theme, initialize, read_object, write_object


class PixelArtTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "我的美术"
        self.out = self.root / "out" / "trial"
        self.example = SKILL / "examples/chest.pixelspec.json"
        initialize(self.root, ["tower", "海港"], 32, [16, 16], "side-view", "fixed-hs", None)
        shutil.copyfile(SKILL / "examples/wood.json", self.root / "themes/海港/materials/wood.json")
        self.project = Project(self.root)

    def draw(self, source=None, themes=None, variants="brass"):
        return drawing.draw(self.project, source or self.example, themes or ["tower"], variants, self.out, None)

    def test_init_and_add_preserve_manual_edits(self):
        marker = self.root / "themes/tower/theme.json"
        marker.write_text('{"lighting":"顶光"}', encoding="utf-8")
        with self.assertRaises(FileExistsError):
            initialize(self.root, ["tower"], 24, [8, 8], "side", "manual", None)
        with self.assertRaises(FileExistsError):
            add_theme(self.root, "tower")
        with self.assertRaises(ValueError):
            add_theme(self.root, "../outside")
        add_theme(self.root, "snow")
        self.assertEqual(Project(self.root).theme("tower").settings["lighting"], "顶光")
        self.assertEqual(Project(self.root).config["world"]["ppu"], 32)
        self.assertEqual(Project(self.root).config["world"]["tileSize"], [16, 16])

    def test_theme_and_variant_are_independent_and_source_is_unchanged(self):
        spec = read_object(self.example)
        with self.assertRaises(ValueError):
            self.project.theme(None)
        self.draw(themes=["tower", "海港"], variants="all")
        rows = read_object(self.out / "report.json")["rows"]
        self.assertEqual([(r["theme"], r["variant"]) for r in rows],
                         [("tower", "brass"), ("tower", "jade"), ("海港", "brass"), ("海港", "jade")])
        for row in rows:
            theme = self.project.theme(row["theme"])
            image = drawing.read_frames(self.out / row["file"])[0][0]
            body = image.getpixel((6, 4))
            trim = image.getpixel((2, 5))
            self.assertEqual(bytes(body[:3]).hex().upper(), theme.materials["wood"]["base"][1:])
            self.assertEqual(bytes(trim[:3]).hex().upper(), theme.materials[row["variant"]]["base"][1:])
        self.assertEqual(spec, read_object(self.example))

    def test_cli_overrides_asset_theme_and_ambiguous_input_fails(self):
        spec = read_object(self.example)
        with contextlib.redirect_stderr(io.StringIO()):
            status = main(["draw", str(self.example), "--project", str(self.root), "--out", str(self.out)])
        self.assertEqual(status, 1)
        self.assertFalse(self.out.exists())
        source = self.root / "drafts/box.json"
        write_object(source, dict(spec, theme="海港"))
        self.assertEqual(self.draw(source)["sources"], ["tower/01/source.aseprite"])

    def test_layered_source_timing_occlusion_and_anchor_survive_readback(self):
        path = self.out / self.draw()["sources"][0]
        frames, info = drawing.read_frames(path)
        self.assertEqual(info["durations"], [400, 120, 280])
        self.assertEqual(info["tags"][0]["to"], 2)
        self.assertEqual(info["slices"], [("anchor", 1)])
        self.assertEqual(frames[0].tobytes(), frames[2].tobytes())
        self.assertNotEqual(frames[0].tobytes(), frames[1].tobytes())
        doc = AseDocument.load(path)
        self.assertIn((144, 80, 48, 255), doc._parse_palette())
        behind = doc.composite_frame(0, only_layer_indices={0})
        self.assertEqual(behind[(7 * 16 + 6) * 4 + 3], 255)
        self.assertNotEqual(behind, frames[0].tobytes())
        enlarged = frames[0].resize((64, 64), Image.Resampling.NEAREST)
        with Image.open(self.out / "preview-x4.png") as preview:
            self.assertEqual(enlarged.tobytes(), preview.crop((0, 0, 64, 64)).tobytes())

    def test_edit_only_changes_selected_frame_and_layer(self):
        source = self.out / self.draw()["sources"][0]
        original = source.read_bytes()
        image, target = self.out / "layer.png", self.out / "edit.aseprite"
        Image.new("RGBA", (16, 16)).save(image)
        drawing.replace_cel(source, "锁扣", 2, image, target)
        a, b = AseDocument.load(source), AseDocument.load(target)
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(a.frames[0].encode(), b.frames[0].encode())
        self.assertEqual(a.frames[2].encode(), b.frames[2].encode())
        self.assertEqual(a.composite_frame(1, exclude_layer_indices={2}), b.composite_frame(1))
        with self.assertRaises(FileExistsError):
            drawing.replace_cel(source, "锁扣", 2, image, source)

    def test_invalid_second_theme_discards_whole_batch(self):
        bad = self.root / "themes/海港/materials/wood.json"
        bad.write_text('{"base":"#FFFFFF"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            self.draw(themes=["tower", "海港"])
        self.assertFalse(self.out.exists())

    def test_busy_directory_retries_publish_without_overwrite(self):
        busy = PermissionError()
        busy.winerror = 5
        publish = drawing.forge_core.publish_directory_no_replace
        attempts = []

        def locked_once(stage, target):
            attempts.append(stage)
            if len(attempts) == 1:
                raise busy
            publish(stage, target)

        with patch.object(drawing.forge_core, "publish_directory_no_replace", locked_once):
            self.draw()
        self.assertEqual(attempts, [attempts[0], attempts[0]])
        before = (self.out / "report.json").read_bytes()
        with self.assertRaises(FileExistsError):
            self.draw()
        self.assertEqual((self.out / "report.json").read_bytes(), before)

    def test_project_with_user_palette_has_no_starter_materials(self):
        palette = self.root / "own.gpl"
        palette.write_text("GIMP Palette\n68 132 200\n", encoding="utf-8")
        folder = self.root / "新项目"
        initialize(folder, ["sky"], 8, [8, 12], "top-down", "strict", palette)
        project = Project(folder)
        self.assertEqual(project.theme(None).master, ("#4484C8",))
        self.assertEqual(project.theme(None).materials, {})
        self.assertFalse(project.theme(None).accepts("#224264"))

    def test_unknown_material_and_off_palette_do_not_publish(self):
        for index, color in enumerate(["@glass.base", "#FF00FE", "#90503088"]):
            spec = read_object(self.example)
            spec["palette"]["w"] = color
            source = self.root / f"fail-{index}.json"
            write_object(source, spec)
            with self.assertRaises(ValueError):
                self.draw(source)
            self.assertFalse(self.out.exists())

    def test_shading_policies(self):
        theme = self.project.theme("tower")
        self.assertTrue(theme.accepts("#482818"))
        self.project.config["palette"]["shading"] = "strict"
        self.assertFalse(self.project.theme("tower").accepts("#482818"))
        material = self.root / "materials/wood.json"
        material.write_text(material.read_text(encoding="utf-8").replace("#5A321E", "#563354"), encoding="utf-8")
        self.project.config["palette"]["shading"] = "manual"
        self.assertTrue(self.project.theme("tower").accepts("#563354"))
        self.project.config["palette"]["shading"] = "fixed-hs"
        with self.assertRaises(ValueError):
            self.project.theme("tower")

    def test_gpl_index_is_not_a_second_material(self):
        folder = self.root / "materials"
        data = "GIMP Palette\n36 20 12\n90 50 30\n144 80 48\n198 110 66\n"
        (folder / "mat-table.gpl").write_text(data, encoding="utf-8")
        write_object(folder / "mat-table.json", {"file": "mat-table.gpl"})
        theme = self.project.theme("tower")
        self.assertEqual(theme.materials["table"], theme.materials["wood"])

    def test_literal_pixelspec_with_outline_and_failing_verify(self):
        source = self.root / "drafts/block.json"
        write_object(source, {"schema": "codeart2d.pixelspec.v1", "canvas": [5, 5],
                              "palette": {"a": "#905030", "b": "#24140C"},
                              "layers": [{"name": "主体", "origin": [1, 1], "rows": ["aaa"]}],
                              "outline": {"mode": "solid", "color": "b"}})
        path = self.out / self.draw(source, variants="all")["sources"][0]
        self.assertTrue(drawing.verify(path, self.project.theme("tower"))["ok"])
        bad = self.out / "outside.png"
        Image.new("RGBA", (2, 1), (255, 0, 254, 255)).save(bad)
        result = drawing.verify(bad, self.project.theme("tower"))
        self.assertEqual(result["frames"][0]["outsideTheme"], {"#FF00FE": 2})
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
