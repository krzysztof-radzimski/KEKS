from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from docx_builder import STUDY_LABELS, write_sermon, write_study


ROOT = Path(__file__).resolve().parents[1]
EXTRACTOR = ROOT / ".agents/skills/extract-5w5-sources/scripts/extract_sources.py"
SCRIPT = ROOT / "tools/qa_sermon.py"
REFERENCE = "Jo 1,2-2,1"
SERMON = f"{REFERENCE} - Kazanie.docx"

READING = [
    ("Czytanie", "Heading2"),
    ("Rozdział 1", "Quote"),
    ("2 Drugi werset pierwszego rozdziału.", "Quote"),
    ("Rozdział 2", "Quote"),
    ("1 Pierwszy werset drugiego rozdziału.", "Quote"),
]


class SermonQaTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        bible = self.root / "Bible.json"
        bible.write_text(
            json.dumps(
                {
                    "books": {
                        "Jo": {
                            "chapters": {
                                "1": {"1": "Początek.", "2": "Drugi werset pierwszego rozdziału."},
                                "2": {
                                    "1": "Pierwszy werset drugiego rozdziału.",
                                    "2": "Powiedział „Amen” i odszedł.",
                                },
                            }
                        }
                    }
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        subprocess.run(
            [
                sys.executable, "-B", str(EXTRACTOR), REFERENCE,
                "--bible", str(bible), "--output-root", str(self.root / "5w5"),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.study = self.root / "5w5" / "Jo" / REFERENCE
        self.write_commentary("> Źródło — dane testowe.\n")
        write_study(
            self.study / f"{REFERENCE} - 5w5.docx",
            "Konspekt studium biblijnego – Jo 1:2–2:1",
            {label: ["Treść wiersza."] for label in STUDY_LABELS},
        )
        self.fragment = self.root / "kazania" / "Jo" / REFERENCE
        self.fragment.mkdir(parents=True)
        self.outline = self.fragment / "szkielet.md"
        self.sermon = self.fragment / SERMON

    def write_commentary(self, sources: str) -> None:
        (self.study / "Commentary.md").write_text(
            "# Wyciąg z komentarza — Jo 1,2–2,1\n\n"
            f"{sources}"
            "> Pominięcia oznaczono `[…]`.\n\n"
            "Wyciąg do testu walidatora.\n",
            encoding="utf-8",
        )

    def run_phase(
        self, phase: str, fragment: Path | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT), str(fragment or self.fragment),
                "--root", str(self.root), "--phase", phase,
            ],
            check=False,
            capture_output=True,
            text=True,
        )

    def write_sermon(self, body: str, introduction: str = "Co zrobisz, gdy Bóg zawoła?") -> None:
        self.outline.write_text("# Szkielet\n\nPlan testowy.\n", encoding="utf-8")
        write_sermon(
            self.sermon,
            [
                ("Kazanie", "Title"),
                (introduction, None),
                *READING,
                ("Objaśnienie", "Heading2"),
                (body, None),
            ],
        )

    def test_checks_only_requested_phase_and_accepts_reading_across_chapters(self) -> None:
        sources = self.run_phase("sources")
        self.assertEqual(sources.returncode, 0, sources.stdout + sources.stderr)

        self.outline.write_text(
            "# Szkielet\n\nCytat kontrolny „Początek.” (Jo 1:1)\n", encoding="utf-8"
        )
        outline = self.run_phase("outline")
        self.assertEqual(outline.returncode, 0, outline.stdout + outline.stderr)
        self.assertIn(f"brak pliku {SERMON}", self.run_phase("final").stdout)

        write_sermon(
            self.sermon,
            [("Kazanie", "Title"), *READING, ("Objaśnienie", "Heading2"),
             ("Przeczytany tekst wymaga objaśnienia.", None)],
        )
        final = self.run_phase("final")
        self.assertEqual(final.returncode, 0, final.stdout + final.stderr)
        self.assertIn("12 słów", final.stdout)
        self.assertNotIn("OSTRZEŻENIE", final.stdout)

    def test_sermon_requires_the_study_of_the_same_passage(self) -> None:
        self.write_sermon("Przeczytany tekst wymaga objaśnienia „Drugi” (Jo 2:1).")
        shutil.rmtree(self.study)
        result = self.run_phase("sources")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("SER007", result.stdout)
        # Recenzja dawnego kazania nadal sprawdza jego DOCX.
        final = self.run_phase("final")
        self.assertIn("SER007", final.stdout)
        self.assertIn("SER003", final.stdout)

    def test_sources_phase_checks_the_study_layout(self) -> None:
        (self.study / f"{REFERENCE} - 5w5.docx").unlink()
        result = self.run_phase("sources")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("DOC001", result.stdout)

    def test_reading_does_not_inherit_changed_text_from_local_bible(self) -> None:
        bible = self.study / "Bible.md"
        bible.write_text(
            bible.read_text(encoding="utf-8").replace("Pierwszy werset", "Zmieniony werset"),
            encoding="utf-8",
        )
        self.write_sermon("Objaśnienie.")
        write_sermon(
            self.sermon,
            [
                (text.replace("Pierwszy werset", "Zmieniony werset"), style)
                for text, style in READING
            ]
            + [("Objaśnienie.", None)],
        )
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("BIB001", result.stdout)
        self.assertIn("SER002", result.stdout)

    def test_reading_needs_verse_numbers_and_the_whole_pericope(self) -> None:
        for reading in (
            [("Czytanie", "Heading2"), ("„Drugi werset pierwszego rozdziału.”", "Quote")],
            READING[:3],
        ):
            with self.subTest(reading=reading):
                self.outline.write_text("# Szkielet\n\nPlan.\n", encoding="utf-8")
                write_sermon(self.sermon, [*reading, ("Objaśnienie tekstu.", None)])
                result = self.run_phase("final")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("SER002", result.stdout)

    def test_checks_quotes_against_the_stated_verse(self) -> None:
        wrong_quote = "„Drugi werset” (Jo 2:1)"
        self.outline.write_text(f"# Szkielet\n\n{wrong_quote}\n", encoding="utf-8")
        outline = self.run_phase("outline")
        self.assertEqual(outline.returncode, 1, outline.stdout + outline.stderr)
        self.assertIn("szkielet.md:3", outline.stdout)
        self.assertIn("SER003", outline.stdout)

        self.write_sermon(wrong_quote)
        final = self.run_phase("final")
        self.assertEqual(final.returncode, 1, final.stdout + final.stderr)
        self.assertIn(f"{SERMON}, akapit 9", final.stdout)
        self.assertIn("SER003", final.stdout)
        self.assertNotIn("SER002", final.stdout)

    def test_checks_a_citation_with_quotes_in_the_bible_text(self) -> None:
        quote = "„Powiedział „Amen” i odszedł.” (Jo 2:2)"
        self.outline.write_text(f"# Szkielet\n\n{quote}\n", encoding="utf-8")
        valid = self.run_phase("outline")
        self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)

        self.outline.write_text(
            f"# Szkielet\n\n{quote.replace('odszedł', 'został')}\n", encoding="utf-8"
        )
        changed = self.run_phase("outline")
        self.assertEqual(changed.returncode, 1, changed.stdout + changed.stderr)
        self.assertIn("SER003", changed.stdout)

    def test_rejects_names_of_source_authors_in_sermon(self) -> None:
        self.write_commentary(
            "> Źródło — Jan Kowalski, *Komentarz testowy* (Warszawa, 2000), sekcja 1.\n"
            "> Źródło — F. F. Bruce, *The Book of the Acts* (Grand Rapids, 1988), sekcja 2.\n"
        )
        self.write_sermon("Jak zauważa Kowalski, tekst jest jasny.")
        named = self.run_phase("final")
        self.assertEqual(named.returncode, 1, named.stdout + named.stderr)
        self.assertIn("SER004", named.stdout)
        self.assertIn("(Kowalski)", named.stdout)

        self.write_sermon("Według Bruce’a i Kowalskiego tekst jest jasny.")
        inflected = self.run_phase("final")
        self.assertEqual(inflected.returncode, 1, inflected.stdout + inflected.stderr)
        self.assertEqual(inflected.stdout.count("SER004"), 2)

        self.write_sermon("Przeczytany tekst wymaga objaśnienia.")
        clean = self.run_phase("final")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertNotIn("SER004", clean.stdout)

    def test_warns_when_sermon_sounds_like_a_lecture_on_commentaries(self) -> None:
        self.write_sermon("Komentatorzy różnią się w tym wykładzie, a nie o wykładzinę.")
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("[OSTRZEŻENIE SER005]"), 2)
        self.assertIn(f"{SERMON}, akapit", result.stdout)

    def test_warns_about_opening_formula_announcements_and_self_answers(self) -> None:
        self.write_sermon(
            "Czy to sprzeczność? Nie. A teraz mój wniosek.",
            introduction="Bracia i siostry, zauważcie, co mówi tekst.",
        )
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("[OSTRZEŻENIE SER006]"), 4)

        self.write_sermon("Paweł nie podaje tu metody. Daje miarę. Krew? Tak mówi stróż.")
        clean = self.run_phase("final")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertNotIn("SER006", clean.stdout)

    def test_rejects_template_markers(self) -> None:
        self.write_sermon("[[Objaśnienie i zastosowanie tej części.]]")
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("SER001", result.stdout)

    def test_exports_sermon_text_for_review_without_overwriting(self) -> None:
        self.write_sermon("Przeczytany tekst wymaga objaśnienia.")
        target = self.root / "kazanie.md"
        command = [
            sys.executable, "-B", str(SCRIPT), str(self.fragment),
            "--root", str(self.root), "--export-text", str(target),
        ]
        exported = subprocess.run(command, check=False, capture_output=True, text=True)
        self.assertEqual(exported.returncode, 0, exported.stdout + exported.stderr)
        text = target.read_text(encoding="utf-8")
        self.assertIn("## Czytanie", text)
        self.assertIn("\n\n2 Drugi werset pierwszego rozdziału.\n\n", text)
        self.assertIn("Przeczytany tekst wymaga objaśnienia.", text)
        again = subprocess.run(command, check=False, capture_output=True, text=True)
        self.assertEqual(again.returncode, 2, again.stdout + again.stderr)

    def test_rejects_directory_outside_sermons(self) -> None:
        result = self.run_phase("sources", self.study)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_repository_template_marks_reading_and_headings(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        self.addCleanup(sys.path.remove, str(ROOT / "tools"))
        from qa_5w5 import docx_paragraphs, read_docx

        paragraphs = docx_paragraphs(read_docx(ROOT / "tools" / "kazanie.docx"))
        headings = {p.text: p.heading for p in paragraphs if p.text.strip()}
        self.assertTrue(headings["Czytanie"])
        self.assertTrue(headings["Kontekst"])
        self.assertTrue(headings["[[Tytuł kazania]]"])
        self.assertFalse(
            next(p.heading for p in paragraphs if p.text.startswith("[[1]]"))
        )


if __name__ == "__main__":
    unittest.main()
