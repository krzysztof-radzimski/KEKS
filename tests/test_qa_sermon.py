from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXTRACTOR = ROOT / ".agents/skills/extract-5w5-sources/scripts/extract_sources.py"
SCRIPT = ROOT / "tools/qa_sermon.py"
REFERENCE = "Jo 1,2-2,1"

READING = """## Czytanie

> ## Rozdział 1
>
> **2** Drugi werset pierwszego rozdziału.
>
> ## Rozdział 2
>
> **1** Pierwszy werset drugiego rozdziału.
"""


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
                "--bible", str(bible), "--output-root", str(self.root / "kazania"),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.fragment = self.root / "kazania" / "Jo" / REFERENCE
        self.outline = self.fragment / "szkielet.md"
        self.sermon = self.fragment / "Kazanie.md"
        (self.fragment / "Commentary.md").write_text(
            "# Wyciąg z komentarza — Jo 1,2–2,1\n\n"
            "> Źródło — dane testowe.\n"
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

    def test_checks_only_requested_phase_and_accepts_reading_across_chapters(self) -> None:
        sources = self.run_phase("sources")
        self.assertEqual(sources.returncode, 0, sources.stdout + sources.stderr)

        self.outline.write_text(
            "# Szkielet\n\nCytat kontrolny „Początek.” (Jo 1:1)\n", encoding="utf-8"
        )
        outline = self.run_phase("outline")
        self.assertEqual(outline.returncode, 0, outline.stdout + outline.stderr)
        self.assertIn("brak pliku Kazanie.md", self.run_phase("final").stdout)

        self.sermon.write_text(
            f"# Kazanie\n\n{READING}\n## Objaśnienie\n\nPrzeczytany tekst wymaga objaśnienia.\n",
            encoding="utf-8",
        )
        final = self.run_phase("final")
        self.assertEqual(final.returncode, 0, final.stdout + final.stderr)
        self.assertIn("12 słów", final.stdout)
        self.assertNotIn("OSTRZEŻENIE", final.stdout)

    def test_reading_does_not_inherit_changed_text_from_local_bible(self) -> None:
        self.outline.write_text("# Szkielet\n\nPlan testowy.\n", encoding="utf-8")
        bible = self.fragment / "Bible.md"
        bible.write_text(
            bible.read_text(encoding="utf-8").replace("Pierwszy werset", "Zmieniony werset"),
            encoding="utf-8",
        )
        reading = READING.replace("Pierwszy werset", "Zmieniony werset")
        self.sermon.write_text(f"# Kazanie\n\n{reading}\nObjaśnienie.\n", encoding="utf-8")

        result = self.run_phase("final")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("BIB001", result.stdout)
        self.assertIn("SER002", result.stdout)

    def test_checks_quotes_against_the_stated_verse(self) -> None:
        wrong_quote = "„Drugi werset” (Jo 2:1)"
        self.outline.write_text(f"# Szkielet\n\n{wrong_quote}\n", encoding="utf-8")
        outline = self.run_phase("outline")
        self.assertEqual(outline.returncode, 1, outline.stdout + outline.stderr)
        self.assertIn("szkielet.md:3", outline.stdout)
        self.assertIn("SER003", outline.stdout)

        self.outline.write_text("# Szkielet\n\nPlan testowy.\n", encoding="utf-8")
        self.sermon.write_text(
            f"# Kazanie\n\n{READING}\n## Objaśnienie\n\n{wrong_quote}\n", encoding="utf-8"
        )
        final = self.run_phase("final")
        self.assertEqual(final.returncode, 1, final.stdout + final.stderr)
        self.assertIn("Kazanie.md", final.stdout)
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

    def write_sermon_body(self, text: str) -> None:
        self.outline.write_text("# Szkielet\n\nPlan testowy.\n", encoding="utf-8")
        self.sermon.write_text(
            f"# Kazanie\n\n{READING}\n## Objaśnienie\n\n{text}\n", encoding="utf-8"
        )

    def test_rejects_names_of_source_authors_in_sermon(self) -> None:
        (self.fragment / "Commentary.md").write_text(
            "# Wyciąg z komentarza — Jo 1,2–2,1\n\n"
            "> Źródło — Jan Kowalski, *Komentarz testowy* (Warszawa, 2000), sekcja 1.\n"
            "> Źródło — F. F. Bruce, *The Book of the Acts* (Grand Rapids, 1988), sekcja 2.\n"
            "> Pominięcia oznaczono `[…]`.\n\n"
            "Wyciąg do testu walidatora.\n",
            encoding="utf-8",
        )
        self.write_sermon_body("Jak zauważa Kowalski, tekst jest jasny.")
        named = self.run_phase("final")
        self.assertEqual(named.returncode, 1, named.stdout + named.stderr)
        self.assertIn("SER004", named.stdout)
        self.assertIn("(Kowalski)", named.stdout)

        self.write_sermon_body("Według Bruce’a i Kowalskiego tekst jest jasny.")
        inflected = self.run_phase("final")
        self.assertEqual(inflected.returncode, 1, inflected.stdout + inflected.stderr)
        self.assertEqual(inflected.stdout.count("SER004"), 2)

        self.write_sermon_body("Przeczytany tekst wymaga objaśnienia.")
        clean = self.run_phase("final")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertNotIn("SER004", clean.stdout)

    def test_warns_when_sermon_sounds_like_a_lecture_on_commentaries(self) -> None:
        self.write_sermon_body("Komentatorzy różnią się w tym wykładzie.")
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("[OSTRZEŻENIE SER005]"), 2)
        self.assertIn("Kazanie.md:", result.stdout)

    def test_warns_about_opening_formula_announcements_and_self_answers(self) -> None:
        self.write_sermon_body(
            "Bracia i siostry, zauważcie, co mówi tekst. Czy to sprzeczność? Nie. "
            "A teraz mój wniosek."
        )
        result = self.run_phase("final")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("[OSTRZEŻENIE SER006]"), 4)

        self.write_sermon_body("Paweł nie podaje tu metody. Daje miarę. Krew? Tak mówi stróż.")
        clean = self.run_phase("final")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertNotIn("SER006", clean.stdout)

    def test_rejects_directory_outside_sermons(self) -> None:
        study = self.root / "5w5" / "Jo" / REFERENCE
        study.mkdir(parents=True)
        result = self.run_phase("sources", study)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
