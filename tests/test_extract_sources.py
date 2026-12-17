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

    def test_book_abbreviation_selects_the_whole_book(self):
        bible = bible_with_verses()
        bible["books"]["2Tm"]["chapters"]["2"] = {"2": "Szósty.", "1": "Piąty."}
        requested = extract.parse_passage("2Tm")
        self.assertTrue(requested.whole_book)
        passage, verses, _ = extract.validate_and_collect(bible, requested)
        self.assertEqual(passage.folder_reference, "2Tm")
        self.assertEqual(
            [(passage.start_chapter, passage.start_verse), (passage.end_chapter, passage.end_verse)],
            [(1, 1), (2, 2)],
        )
        self.assertEqual([(chapter, number) for chapter, number, _ in verses][-2:], [(2, 1), (2, 2)])
        markdown = extract.format_bible_markdown(passage, verses)
        self.assertTrue(markdown.startswith("# 2Tm\n"))
        self.assertIn("## Rozdział 2\n\n**1** Piąty.", markdown)

    def test_malformed_references_are_rejected(self):
        for raw in ("2Tm2,20-26", "2Tm 2,", "2 Tm 2,20"):
            with self.subTest(raw=raw), self.assertRaises(extract.ExtractionError):
                extract.parse_passage(raw)

    def test_whole_book_cli_writes_the_book_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            command = [sys.executable, str(MODULE_PATH), "2Tm", "--bible", str(ROOT / "Bible.json")]
            dry_run = subprocess.run(
                [*command, "--dry-run"], cwd=root, capture_output=True, text=True
            )
            self.assertEqual(dry_run.returncode, 0, dry_run.stderr)
            self.assertIn("Fragment: 2Tm (cała księga)", dry_run.stdout)
            self.assertIn("Wersety: 83", dry_run.stdout)

            export = root / "logos-export.md"
            export.write_text("# Komentarz\n", encoding="utf-8")
            rejected = subprocess.run(
                [*command, "--commentary", str(export)], cwd=root, capture_output=True, text=True
            )
            self.assertEqual(rejected.returncode, 2)
            self.assertIn("--commentary", rejected.stderr)

            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            book = root / "5w5" / "2Tm" / "2Tm"
            self.assertEqual([path.name for path in book.iterdir()], ["Bible.md"])
            text = (book / "Bible.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# 2Tm\n"))
            self.assertIn("## Rozdział 4", text)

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

    def test_commentary_heading_uses_en_dash_without_changing_the_excerpt(self):
        passage, _, ordinals = extract.validate_and_collect(
            bible_with_verses(), extract.parse_passage("2Tm 1,2-3")
        )
        source = "### Sekcja (2 Tim 1:2–3)\n\nTekst — z oryginalną interpunkcją.\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "komentarz.md"
            path.write_text(source, encoding="utf-8")
            sections, lines = extract.locate_commentary_sections(path, passage, ordinals, None)
            result = extract.format_commentary_markdown(passage, sections, lines)
        self.assertTrue(result.startswith("# Wyciąg z komentarza – 2Tm 1,2–3\n"))
        self.assertTrue(result.endswith(source))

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
