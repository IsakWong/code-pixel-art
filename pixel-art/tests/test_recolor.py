"""换色应当只影响指定的像素来源，并保留图层、帧和透明度。"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
from pixel_art import main
from pixelartkit import drawing
from pixelartkit.colors import rgb
from pixelartkit.project import Project, initialize, read_gpl, read_object, write_object


class RecolorTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.example = SKILL / "examples/woodland"
        self.night = self.example / "palettes/night.gpl"
        self.project = Project(self.example)

    def cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main([*map(str, args), "--project", str(self.example)])

    def test_bundled_palettes_match_the_reviewed_sources_and_viewer(self):
        approved = {"cosmic-space", "cyberpunk-neon-city", "dead-city-post-apocalyptic",
                    "deep-sea", "fantasy-rpg", "horror-dark", "retro-8-bit", "underwater-ruins",
                    "western-desert"}
        files = {f"palettes/paleto/{key}.gpl" for key in approved}
        for example, keys in (("woodland", ["day", "night"]), ("neonroof", ["moon", "pulse", "dawn"]),
                              ("seedshop", ["solarium"])):
            files.update(f"examples/{example}/palettes/{key}.gpl" for key in keys)
        self.assertEqual({p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*.gpl")}, files)

        def packed(name):
            script = (SKILL / f"viewer/{name}.js").read_text(encoding="utf-8")
            return json.loads(script.split(" = ", 1)[1].rstrip(";\n"))

        woodland = packed("woodland")
        palettes = woodland["palettes"]
        self.assertEqual(set(palettes), approved | {"day", "night", "maple"})
        for key in approved:
            path = SKILL / f"palettes/paleto/{key}.gpl"
            self.assertIn("# CC0 / Paleto", path.read_text(encoding="utf-8").splitlines())
            self.assertEqual(palettes[key]["colors"], read_gpl(path))
            self.assertEqual(palettes[key]["license"], "CC0")
            self.assertEqual(palettes[key]["source"], f"https://lospec.com/palette-list/{key}")
            self.assertNotIn("slots", palettes[key])
        links = woodland["externalPalettes"]
        self.assertEqual(len({url for name, url in links}), 41)
        for lang in ("README.md", "README.zh-CN.md"):
            catalog = (SKILL / "palettes" / lang).read_text(encoding="utf-8")
            for name, url in links:
                self.assertIn(f"[{name}]({url})", catalog)
        shop = Project(SKILL / "examples/seedshop").theme("solarium")
        self.assertEqual(packed("seedshop")["palettes"], {"solarium": {"colors": list(shop.master)}})

    def test_gpl_remaps_all_opaque_pixels_and_verify_uses_same_target(self):
        spec = self.example / "objects/cottage.pixelspec.json"
        before = spec.read_bytes()
        day, night = self.root / "day", self.root / "night"
        self.assertEqual(self.cli("draw", spec, "--out", day), 0)
        self.assertEqual(self.cli("draw", spec, "--palette", self.night, "--out", night), 0)
        path = Path("forest/01/source.aseprite")
        original, info = drawing.read_frames(day / path)
        swapped, new_info = drawing.read_frames(night / path)
        self.assertEqual(info, new_info)
        source = self.project.theme(None)
        target = self.project.theme(None, self.night)
        mapping = dict(zip(map(rgb, source.master), map(rgb, target.master)))
        expected = original[0].copy()
        for x in range(expected.width):
            for y in range(expected.height):
                pixel = original[0].getpixel((x, y))
                if pixel[3]:
                    expected.putpixel((x, y), (*mapping[pixel[:3]], pixel[3]))
        self.assertEqual(expected.tobytes(), swapped[0].tobytes())
        self.assertEqual(self.cli("verify", night / path, "--palette", self.night), 0)
        self.assertEqual(self.cli("verify", night / path), 1)
        self.assertEqual(spec.read_bytes(), before)
        self.assertEqual(source.master, self.project.theme(None).master)

    def test_same_rgb_does_not_imply_same_material_and_swaps_precede_gpl(self):
        source = self.project.theme(None)
        color = source.materials["leaves"]["base"]
        spec = {"palette": {"a": "@leaves.base", "b": "@undergrowth.base", "c": color.lower()},
                "variants": {"亮": {"a": "@leaves.highlight", "c": color + "FF"}}}
        self.assertEqual(set(source.resolve(spec)["palette"].values()), {color, color.lower()})
        target = self.project.theme(None, self.night)
        result = target.resolve(spec, {"leaves": "maple"})
        mapping = dict(zip(source.master, target.master))
        self.assertEqual(result["palette"], {"a": mapping[source.materials["maple"]["base"]],
                                             "b": mapping[color], "c": mapping[color]})
        self.assertEqual(result["variants"]["亮"]["a"], mapping[source.materials["maple"]["highlight"]])
        self.assertEqual(result["variants"]["亮"]["c"], mapping[color])
        self.assertEqual(spec["palette"]["a"], "@leaves.base")

    def test_multiple_materials_and_report(self):
        spec = self.example / "objects/oak.pixelspec.json"
        destination = self.root / "tree"
        self.assertEqual(self.cli("draw", spec, "--material", "leaves=maple", "--material", "timber=river",
                                  "--out", destination), 0)
        self.assertEqual(read_object(destination / "report.json")["materials"],
                         {"leaves": "maple", "timber": "river"})
        self.assertTrue(drawing.verify(destination / "forest/01/source.aseprite", self.project.theme(None))["ok"])

    def test_bad_swaps_do_not_publish(self):
        spec = self.example / "objects/oak.pixelspec.json"
        output = self.root / "bad"
        short = self.root / "short.gpl"
        short.write_text("GIMP Palette\n1 2 3\n", encoding="utf-8")
        for options in (("--palette", short), ("--material", "leaves="), ("--material", "leaves=unknown"),
                        ("--material", "grass=stone"), ("--material", "leaves=maple", "--material", "leaves=grass")):
            with self.subTest(options=options):
                self.assertEqual(self.cli("draw", spec, "--out", output, *options), 1)
                self.assertFalse(output.exists())

    def test_fixed_hs_scales_explicit_shades_and_rejects_ambiguous_literal(self):
        master = self.root / "source.gpl"
        master.write_text("GIMP Palette\n160 80 40\n", encoding="utf-8")
        other = self.root / "target.gpl"
        other.write_text("GIMP Palette\n20 40 80\n", encoding="utf-8")
        root = self.root / "art"
        initialize(root, ["woods"], 16, [16, 16], "top-down", "fixed-hs", master)
        write_object(root / "materials/bark.json", {"occlusion": "#28140A", "shadow": "#502814",
                                                    "base": "#A05028", "highlight": "#C86432"})
        theme = Project(root).theme(None, other)
        spec = {"palette": {"b": "@bark.base", "s": "@bark.shadow", "h": "@bark.highlight"}}
        self.assertEqual(theme.resolve(spec)["palette"], {"b": "#142850", "s": "#0A1428", "h": "#193264"})
        with self.assertRaisesRegex(ValueError, "色位"):
            theme.resolve({"palette": {"s": "#502814"}})

    def test_duplicate_source_slots_need_one_target(self):
        duplicate = self.root / "two.gpl"
        duplicate.write_text("GIMP Palette\n1 2 3\n1 2 3\n", encoding="utf-8")
        root = self.root / "art"
        initialize(root, ["woods"], 16, [16, 16], "top-down", "strict", duplicate)
        self.assertEqual(Project(root).theme(None, duplicate).slots, {"#010203": "#010203"})
        conflict = self.root / "conflict.gpl"
        conflict.write_text("GIMP Palette\n1 2 3\n4 5 6\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "多个目标色"):
            Project(root).theme(None, conflict)


if __name__ == "__main__":
    unittest.main()
