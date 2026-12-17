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
        self.write_commentary()
        write_study(
            self.study / f"{REFERENCE} - 5w5.docx",
            "Konspekt studium biblijnego – Jo 1:2–2:1",
            {label: ["Treść wiersza."] for label in STUDY_LABELS},
        )
        self.fragment = self.root / "kazania" / "Jo" / REFERENCE
        self.fragment.mkdir(parents=True)
        self.outline = self.fragment / "szkielet.md"
        self.sermon = self.fragment / SERMON

    def write_commentary(self, authors: tuple[str, ...] = ("Mewa", "Kos", "Kruk")) -> None:
        sources = "".join(
            f"> Źródło – {author}, *Komentarz*, seria, s. 1, logosres:test{index}.\n"
            for index, author in enumerate(authors)
        )
        extracts = "\n".join(
            f"## {author}, *Komentarz* (seria)\n\nWyciąg do testu {index}.\n"
            for index, author in enumerate(authors)
        )
        (self.study / "Commentary.md").write_text(
            "# Wyciąg z komentarza – Jo 1,2–2,1\n\n"
            f"{sources}"
            "> Priority – 3\n"
            "> Pominięcia oznaczono `[…]`.\n\n"
            f"{extracts}",
            encoding="utf-8",
        )

    def write_outline(self, extra: str = "") -> None:
        self.outline.write_text(
            "# Jo 1:2–2:1 – szkielet kazania\n\n"
            f"{extra}\n\n"
            "**Główna myśl kazania:** Bóg zwraca się do nas.\n\n"
            "**Planowana odpowiedź:** Mamy Go usłyszeć.\n\n"
            "## Plan kazania\n\nSłowa z Jo 1:2 prowadzą do Jo 2:1.\n\n"
            "## Rejestr tez\n\nZwiązek obu wersetów objaśnia Mewa na s. 1.\n",
            encoding="utf-8",
        )

    def run_phase(
        self, phase: str, fragment: Path | None = None, *, archive_review: bool = False
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT), str(fragment or self.fragment),
                "--root", str(self.root), "--phase", phase,
                *(["--archive-review"] if archive_review else []),
            ],
            check=False,
            capture_output=True,
            text=True,
        )

    def write_sermon(self, body: str, introduction: str = "Co zrobisz, gdy Bóg zawoła?") -> None:
        self.write_outline()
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

        self.write_outline("Cytat kontrolny „Początek.” (Jo 1:1)")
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

    def test_sermon_cannot_use_an_empty_or_unrelated_study(self) -> None:
        for reference, item, code in (
            ("Jo 1:2–2:1", "[[Kontekst]]", "DOC001"),
            ("Jo 1:2–2:1", "", "DOC001"),
            ("Jo 2:2", "Treść wiersza.", "REF002"),
        ):
            with self.subTest(reference=reference, item=item):
                write_study(
                    self.study / f"{REFERENCE} - 5w5.docx",
                    f"Konspekt studium biblijnego – {reference}",
                    {label: [item] for label in STUDY_LABELS},
                )
                result = self.run_phase("sources")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(code, result.stdout)

    def test_archive_review_reports_missing_priority_and_old_outline(self) -> None:
        path = self.study / "Commentary.md"
        path.write_text(path.read_text().replace("> Priority – 3\n", ""), encoding="utf-8")
        self.outline.write_text("# Szkielet\n\nZastany plan.\n", encoding="utf-8")
        current = self.run_phase("outline")
        self.assertIn("[BŁĄD COM004]", current.stdout)
        self.assertIn("[BŁĄD SER009]", current.stdout)
        archive = self.run_phase("outline", archive_review=True)
        self.assertEqual(archive.returncode, 0, archive.stdout + archive.stderr)
        self.assertIn("[RECENZJA COM004]", archive.stdout)
        self.assertIn("[RECENZJA SER009]", archive.stdout)
        self.assertIn("Diagnoza archiwalna", archive.stdout)

    def test_outline_checks_both_sentences_plan_and_claims(self) -> None:
        self.write_outline()
        original = self.outline.read_text()
        for before, after, code in (
            ("Jo 1:2–2:1", "Jo 1:1", "SER009"),
            ("**Planowana odpowiedź:**", "**Inne pole:**", "SER009"),
            ("Bóg zwraca się do nas.", "Bóg mówi. Słuchamy.", "DOC002"),
            ("Mamy Go usłyszeć.", "<Jedno zdanie o przemianie.>", "DOC002"),
            ("Słowa z Jo 1:2 prowadzą do Jo 2:1.", "<!-- brak planu -->", "SER009"),
            ("Słowa z Jo 1:2 prowadzą do Jo 2:1.", "- <tok myśli>", "SER009"),
            ("Związek obu wersetów objaśnia Mewa na s. 1.", "- TODO\n- TBD", "SER009"),
            ("Związek obu wersetów objaśnia Mewa na s. 1.", "### Nagłówek", "SER009"),
            ("## Rejestr tez", "## Coś innego", "SER009"),
        ):
            with self.subTest(before=before):
                self.outline.write_text(original.replace(before, after), encoding="utf-8")
                result = self.run_phase("outline")
                self.assertIn(f"[BŁĄD {code}]", result.stdout)

    def test_hidden_plan_and_fields_do_not_count(self) -> None:
        self.write_outline()
        title, rest = self.outline.read_text().split("\n", 1)
        self.outline.write_text(f"{title}\nZamówienie.\n<!--\n{rest}\n-->\n", encoding="utf-8")
        self.assertIn("[BŁĄD SER009]", self.run_phase("outline").stdout)

    def test_intro_and_reading_alone_are_not_a_sermon(self) -> None:
        self.write_outline()
        for ending in ([], [("Objaśnienie", "Heading2"), ("TODO", None)]):
            with self.subTest(ending=ending):
                write_sermon(self.sermon, [("Wstęp do czytania.", None), *READING, *ending])
                self.assertIn("[BŁĄD SER001]", self.run_phase("final").stdout)

    def write_signed_reading(self, lines: list[str], body: str = "Objaśnienie tekstu.") -> None:
        self.write_outline()
        write_sermon(
            self.sermon,
            [READING[0], *((line, "Quote") for line in lines), ("Objaśnienie", "Heading2"), (body, None)],
        )

    def test_signed_reading_only_identifies_translation_in_archive_review(self) -> None:
        for lines in (
            ["„Pierwszy akapit. Drugi akapit.” (Jo 1:2–2:1, BW)"],
            ["„Pierwszy akapit.", "Drugi akapit.”", "(Jo 1:2-2:1, EKU)."],
        ):
            with self.subTest(lines=lines):
                self.write_signed_reading(lines)
                self.assertIn("[BŁĄD SER002]", self.run_phase("final").stdout)
                archive = self.run_phase("final", archive_review=True)
                self.assertEqual(archive.returncode, 0, archive.stdout + archive.stderr)
                self.assertEqual(archive.stdout.count("[RECENZJA SER008]"), 1)
                self.assertIn("Nie zweryfikowano brzmienia", archive.stdout)
                self.assertNotIn("Orientacyjna długość", archive.stdout)

    def test_archive_reading_requires_correct_scope_and_version(self) -> None:
        for line in (
            "„Słowa.” (Jo 1:2, BW)",
            "„Słowa.” (Jo 1:2–2:1, EIB)",
            "„Słowa.” (Jo 1:2–2:1)",
            "„Słowa.” (Jo 1:2–2:1, EKU) Komentarz do czytania.",
        ):
            with self.subTest(line=line):
                self.write_signed_reading([line])
                self.assertIn("[BŁĄD SER002]", self.run_phase("final", archive_review=True).stdout)

    def test_reading_version_does_not_spread_to_other_quotes(self) -> None:
        self.write_signed_reading(
            ["„Słowa.” (Jo 1:2–2:1, BW)"],
            "„Inne słowa.” (Jo 1:2, BW) oraz „Błąd.” (Jo 2:1) i „Błąd.” (Jo 1:1, EIB)",
        )
        archive = self.run_phase("final", archive_review=True)
        self.assertEqual(archive.stdout.count("[RECENZJA SER008]"), 2, archive.stdout)
        self.assertEqual(archive.stdout.count("[BŁĄD SER003]"), 2, archive.stdout)
        self.write_outline("„Inne słowa.” (Jo 1:2, BW)")
        self.assertIn("[BŁĄD SER008]", self.run_phase("outline").stdout)

    def test_checks_spacing_and_reading_heading(self) -> None:
        self.write_outline()
        for index, replacement in (
            (0, ("Czytanie", None)),
            (2, ("2 Drugi  werset pierwszego rozdziału.", "Quote")),
        ):
            with self.subTest(index=index):
                changed = READING.copy()
                changed[index] = replacement
                write_sermon(self.sermon, [*changed, ("Objaśnienie", "Heading2"), ("Treść.", None)])
                self.assertIn("[BŁĄD SER002]", self.run_phase("final").stdout)
        self.write_sermon("„Drugi  werset” (Jo 1:2)")
        result = self.run_phase("final")
        self.assertIn("[BŁĄD SER003]", result.stdout)
        self.assertIn("tylko odstępów", result.stdout)
        for space in ("\u00a0", "\u202f"):
            with self.subTest(space=space):
                self.write_sermon(f"„Błąd.”{space}(Jo 1:2)")
                result = self.run_phase("final")
                self.assertIn("[BŁĄD SER003]", result.stdout)
                self.assertNotIn("tylko odstępów", result.stdout)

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
                self.write_outline()
                write_sermon(self.sermon, [*reading, ("Objaśnienie tekstu.", None)])
                result = self.run_phase("final")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("SER002", result.stdout)

    def test_checks_quotes_against_the_stated_verse(self) -> None:
        wrong_quote = "„Drugi werset” (Jo 2:1)"
        self.write_outline(wrong_quote)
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
        self.write_outline(quote)
        valid = self.run_phase("outline")
        self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)

        self.write_outline(quote.replace("odszedł", "został"))
        changed = self.run_phase("outline")
        self.assertEqual(changed.returncode, 1, changed.stdout + changed.stderr)
        self.assertIn("SER003", changed.stdout)

    def test_rejects_names_of_source_authors_in_sermon(self) -> None:
        self.write_commentary(("Jan Kowalski", "F. F. Bruce", "Mewa"))
        path = self.study / "Commentary.md"
        path.write_text(path.read_text().replace("– F. F.", "\u2014 F. F."), encoding="utf-8")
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

    def test_leaves_literary_vocabulary_to_review(self) -> None:
        self.write_sermon("Komentatorzy różnią się w tym wykładzie, a nie o wykładzinę.")
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("[RECENZJA SER005]"), 2)
        self.assertIn(f"{SERMON}, akapit", result.stdout)

    def test_surname_resembling_another_word_requires_review(self) -> None:
        self.write_sermon("Według Kossaka scena wyglądała inaczej.")
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[RECENZJA SER004]", result.stdout)

    def test_allows_addressing_listeners_and_answering_a_question(self) -> None:
        self.write_sermon(
            "Czy to sprzeczność? Nie. A teraz mój wniosek.",
            introduction="Bracia i siostry, zauważcie, co mówi tekst.",
        )
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("SER006", result.stdout)
        self.assertIn("[RECENZJA SEM004]", result.stdout)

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
