from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = (
    ROOT
    / ".agents"
    / "skills"
    / "extract-5w5-sources"
    / "scripts"
    / "extract_sources.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("extract_sources_for_tests", MODULE_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


extract = load_module()


def bible_with_verses(verses: dict[str, str] | None = None) -> dict:
    return {
        "books": {
            "2Tm": {
                "chapters": {
                    "1": verses
                    if verses is not None
                    else {"1": "Pierwszy.", "2": "Drugi.", "3": "Trzeci.", "4": "Czwarty."}
                }
            }
        }
    }


class PassageTests(unittest.TestCase):
    def test_extracts_bible_without_a_root_commentary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            command = [
                sys.executable,
                str(MODULE_PATH),
                "2Tm 2,20-26",
                "--bible",
                str(ROOT / "Bible.json"),
            ]
            dry_run = subprocess.run(
                [*command, "--dry-run"], cwd=root, capture_output=True, text=True
            )
            self.assertEqual(dry_run.returncode, 0, dry_run.stderr)
            self.assertEqual(list(root.iterdir()), [])

            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            fragment = root / "5w5" / "2Tm" / "2Tm 2,20-26"
            self.assertEqual([path.name for path in fragment.iterdir()], ["Bible.md"])
            self.assertEqual(
                (fragment / "Bible.md").read_bytes(),
                (ROOT / "5w5" / "2Tm" / fragment.name / "Bible.md").read_bytes(),
            )

    def test_parses_same_and_cross_chapter_ranges(self):
        same = extract.parse_passage("2Tm 2:20-26")
        cross = extract.parse_passage("2Tm 1,15-2,7")
        self.assertEqual(same.folder_reference, "2Tm 2,20-26")
        self.assertEqual(cross.folder_reference, "2Tm 1,15-2,7")

    def test_whole_chapter_is_normalized_and_sorted(self):
        bible = bible_with_verses({"3": "Trzeci.", "1": "Pierwszy.", "2": "Drugi."})
        passage, verses, _ = extract.validate_and_collect(
            bible, extract.parse_passage("2Tm 1")
        )
        self.assertEqual(passage.folder_reference, "2Tm 1,1-3")
        self.assertEqual([number for _, number, _ in verses], [1, 2, 3])

    def test_empty_chapter_reports_domain_error(self):
        with self.assertRaisesRegex(extract.ExtractionError, "nie zawiera wersetów"):
            extract.validate_and_collect(
                bible_with_verses({}), extract.parse_passage("2Tm 1")
            )

    def test_missing_verse_reports_domain_error(self):
        with self.assertRaisesRegex(extract.ExtractionError, "brakujący werset"):
            extract.validate_and_collect(
                bible_with_verses({"1": "Pierwszy.", "3": "Trzeci."}),
                extract.parse_passage("2Tm 1,1-3"),
            )

    def test_smallest_commentary_section_wins(self):
        bible = bible_with_verses()
        passage, _, ordinals = extract.validate_and_collect(
            bible, extract.parse_passage("2Tm 1,2-3")
        )
        commentary = (
            "## Major (2 Tim 1:1–4)\n\nMajor.\n\n"
            "### Minor (2 Tim 1:2–3)\n\nMinor.\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Commentary.md"
            path.write_text(commentary, encoding="utf-8")
            sections, _ = extract.locate_commentary_sections(
                path, passage, ordinals, None
            )
        self.assertEqual([section.reference for section in sections], ["2 Tim 1:2–3"])

    def test_crossing_target_uses_multiple_sections(self):
        bible = bible_with_verses()
        passage, _, ordinals = extract.validate_and_collect(
            bible, extract.parse_passage("2Tm 1,2-3")
        )
        commentary = (
            "### First (2 Tim 1:1–2)\n\nFirst.\n\n"
            "### Second (2 Tim 1:3–4)\n\nSecond.\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Commentary.md"
            path.write_text(commentary, encoding="utf-8")
            sections, _ = extract.locate_commentary_sections(
                path, passage, ordinals, None
            )
        self.assertEqual(len(sections), 2)


if __name__ == "__main__":
    unittest.main()
