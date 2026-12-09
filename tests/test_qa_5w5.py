from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "qa_5w5.py"


def load_module():
    spec = importlib.util.spec_from_file_location("qa_5w5_for_tests", MODULE_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


qa = load_module()


class QaFixture:
    def __init__(self, base: Path):
        self.root = base
        self.fragment = base / "5w5" / "2Tm" / "2Tm 2,1-2"
        self.fragment.mkdir(parents=True)
        bible = {
            "books": {
                "2Tm": {
                    "chapters": {"2": {"1": "Pierwszy werset.", "2": "Drugi werset."}}
                },
                "Dz": {"chapters": {"1": {"1": "Tekst z Dziejów."}}},
            }
        }
        (base / "Bible.json").write_text(
            json.dumps(bible, ensure_ascii=False), encoding="utf-8"
        )
        source_commentary = (
            "# Komentarz\n\n"
            "### Jednostka (2 Tim 2:1–2)\n\n"
            "Pierwsza linia.\n\n"
            "Pominięta linia.\n\n"
            "Trzecia linia.\n"
        )
        self.commentary_source = base / "logos-export.md"
        self.commentary_source.write_text(source_commentary, encoding="utf-8")

        requested = qa.EXTRACTOR.parse_passage("2Tm 2,1-2")
        loaded = qa.EXTRACTOR.load_bible(base / "Bible.json")
        passage, verses, _ = qa.EXTRACTOR.validate_and_collect(loaded, requested)
        (self.fragment / "Bible.md").write_text(
            qa.EXTRACTOR.format_bible_markdown(passage, verses), encoding="utf-8"
        )
        local_commentary = (
            "# Wyciąg z Commentary.md — 2Tm 2,1–2\n\n"
            "> Wyciąg z głównego `Commentary.md` dotyczący 2Tm 2,1–2. "
            "Pominięcia oznaczono `[…]`.\n\n"
            "### Jednostka (2 Tim 2:1–2)\n\n"
            "Pierwsza linia.\n\n"
            "[…]\n\n"
            "Trzecia linia.\n"
        )
        (self.fragment / "Commentary.md").write_text(
            local_commentary, encoding="utf-8"
        )
        (self.fragment / "5w5.pdf").write_bytes(b"%PDF-1.7\n")
        self.write_document()

    def write_document(self, extra: str = "") -> None:
        document = f"""# 2Tm 2:1–2 — 5w5

## 1. Kontekst

Krótki kontekst fragmentu.

## 2. Struktura

- **2:1–2:** Funkcja tej części.

## 3. GMF + ORPS

**GMF:** Autor przekazuje główną myśl fragmentu.

**ORPS:** Pierwotni odbiorcy mieli odpowiedzieć wiernością.

## 4. Teologia biblijna

Fragment wpisuje się w przesłanie Biblii.

## 5. Zastosowanie

Współczesny czytelnik zachowuje kierunek pierwotnej odpowiedzi. {extra}
"""
        (self.fragment / "5w5.md").write_text(document, encoding="utf-8")


def errors(issues):
    return [issue for issue in issues if issue.level == "BŁĄD"]


class QaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.fixture = QaFixture(Path(self.temp.name))

    def tearDown(self):
        self.temp.cleanup()

    def validate(self, phase: str = "final"):
        return qa.validate_fragment(
            self.fixture.root,
            self.fixture.fragment,
            phase=phase,
            commentary_path=self.fixture.commentary_source,
        )

    def test_valid_fixture_has_no_hard_errors(self):
        self.assertEqual(errors(self.validate()), [])

    def test_sources_phase_does_not_require_document(self):
        (self.fixture.fragment / "5w5.md").unlink()
        (self.fixture.fragment / "5w5.pdf").unlink()
        self.assertEqual(errors(self.validate("sources")), [])

    def test_final_phase_requires_a_pdf(self):
        path = self.fixture.fragment / "5w5.pdf"
        path.unlink()
        self.assertIn("PDF001", [issue.code for issue in errors(self.validate())])
        self.assertEqual(errors(self.validate("outline")), [])

        path.write_text("# 5w5", encoding="utf-8")
        self.assertIn("PDF002", [issue.code for issue in errors(self.validate())])

    def test_default_validation_uses_attributed_local_commentary(self):
        path = self.fixture.fragment / "Commentary.md"
        excerpt = (
            "# Wyciąg z komentarza — 2Tm 2,1–2\n\n"
            "> Źródło — Komentarz testowy, sekcja 2Tm 2:1–2 (Logos).\n"
            "> Pominięcia oznaczono `[…]`.\n\n"
            "### Jednostka (2 Tim 2:1–2)\n\n"
            "Pierwsza linia.\n\n[…]\n\nTrzecia linia.\n"
        )
        self.fixture.commentary_source.unlink()
        for text, expected_codes in (
            (excerpt, []),
            (excerpt.replace("Źródło — Komentarz testowy", "Luźne notatki"), ["COM002"]),
            (excerpt.replace("\n[…]\n", "\n[...]\n"), ["COM003"]),
        ):
            with self.subTest(expected_codes=expected_codes):
                path.write_text(text, encoding="utf-8")
                issues = qa.validate_fragment(
                    self.fixture.root, self.fixture.fragment, phase="sources"
                )
                self.assertEqual([issue.code for issue in errors(issues)], expected_codes)

    def test_outline_can_validate_external_correction_plan(self):
        target = self.fixture.fragment / "5w5.md"
        original = target.read_text(encoding="utf-8")
        plan = Path(self.temp.name) / "outline.md"
        plan.write_text(original, encoding="utf-8")

        target.write_text(
            original.replace("## 5. Zastosowanie", "### Zastosowanie"),
            encoding="utf-8",
        )
        issues = qa.validate_fragment(
            self.fixture.root,
            self.fixture.fragment,
            phase="outline",
            document_path=plan,
            commentary_path=self.fixture.commentary_source,
        )

        self.assertEqual(errors(issues), [])
        self.assertIn("### Zastosowanie", target.read_text(encoding="utf-8"))

    def test_external_correction_plan_is_really_validated(self):
        plan = Path(self.temp.name) / "outline.md"
        plan.write_text(
            (self.fixture.fragment / "5w5.md")
            .read_text(encoding="utf-8")
            .replace("## 5. Zastosowanie", "### Zastosowanie"),
            encoding="utf-8",
        )

        issues = qa.validate_fragment(
            self.fixture.root,
            self.fixture.fragment,
            phase="outline",
            document_path=plan,
            commentary_path=self.fixture.commentary_source,
        )

        self.assertIn("DOC001", [issue.code for issue in errors(issues)])

    def test_changed_bible_text_is_rejected(self):
        path = self.fixture.fragment / "Bible.md"
        path.write_text(path.read_text(encoding="utf-8").replace("Pierwszy", "Zmieniony"), encoding="utf-8")
        self.assertIn("BIB001", [issue.code for issue in errors(self.validate())])

    def test_changed_commentary_text_is_rejected(self):
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(path.read_text(encoding="utf-8").replace("Trzecia", "Zmieniona"), encoding="utf-8")
        self.assertIn("COM002", [issue.code for issue in errors(self.validate())])

    def test_unmarked_terminal_commentary_cut_is_rejected(self):
        path = self.fixture.commentary_source
        path.write_text(
            path.read_text(encoding="utf-8") + "\nNieoznaczony dalszy materiał.\n",
            encoding="utf-8",
        )
        self.assertIn("COM003", [issue.code for issue in errors(self.validate())])

    def test_missing_section_is_rejected(self):
        path = self.fixture.fragment / "5w5.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## 5. Zastosowanie", "### Zastosowanie"), encoding="utf-8")
        self.assertIn("DOC001", [issue.code for issue in errors(self.validate())])

    def test_reference_with_comma_is_rejected(self):
        self.fixture.write_document("Porównaj 2Tm 2,1–2.")
        self.assertIn("DOC003", [issue.code for issue in errors(self.validate())])

    def test_decimal_number_is_not_treated_as_comma_reference(self):
        self.fixture.write_document("Sytuacja trwała około 2,5 roku.")
        self.assertNotIn("DOC003", [issue.code for issue in errors(self.validate())])

    def test_nonexistent_explicit_reference_is_rejected(self):
        self.fixture.write_document("Porównaj 2Tm 2:99.")
        self.assertIn("DOC004", [issue.code for issue in errors(self.validate())])

    def test_nonexistent_implicit_reference_is_rejected(self):
        self.fixture.write_document("Porównaj 2:99.")
        self.assertIn("DOC004", [issue.code for issue in errors(self.validate())])

    def test_abbreviated_reference_inherits_last_explicit_book(self):
        self.fixture.write_document("Porównaj Dz 1:1; 2:1.")
        self.assertIn("DOC004", [issue.code for issue in errors(self.validate())])

    def test_typo_in_book_abbreviation_is_rejected(self):
        self.fixture.write_document("Porównaj 2Tn 2:1.")
        self.assertIn("DOC004", [issue.code for issue in errors(self.validate())])

    def test_unknown_book_abbreviation_is_rejected(self):
        self.fixture.write_document("Porównaj Qq 2:1.")
        self.assertIn("DOC004", [issue.code for issue in errors(self.validate())])

    def test_compact_verse_lists_are_fully_validated(self):
        self.fixture.write_document("Porównaj 2Tm 2:1.2.")
        self.assertNotIn("DOC004", [issue.code for issue in errors(self.validate())])
        for reference in ("2Tm 2:1.99–100", "2Tm 2:1; 99–100"):
            with self.subTest(reference=reference):
                self.fixture.write_document(f"Porównaj {reference}.")
                self.assertIn("DOC004", [issue.code for issue in errors(self.validate())])

        self.fixture.write_document("Porównaj 2Tm 2:1.1-2.")
        self.assertIn("DOC003", [issue.code for issue in errors(self.validate())])

    def test_reference_format_rejects_wrong_dash_and_verse_suffix(self):
        for reference in (
            "2Tm 2:1-2",
            "2Tm 2:1—2",
            "2Tm 2:1a",
            "2Tm 2:1 – 2",
            "2Tm 2:1–2–99",
        ):
            with self.subTest(reference=reference):
                self.fixture.write_document(f"Porównaj {reference}.")
                self.assertIn("DOC003", [issue.code for issue in errors(self.validate())])

    def test_exact_direct_biblical_quote_is_accepted(self):
        self.fixture.write_document("„Pierwszy werset.” (2Tm 2:1).")
        self.assertNotIn("BIB002", [issue.code for issue in errors(self.validate())])

    def test_exact_quote_from_other_book_with_reference_is_accepted(self):
        self.fixture.write_document("„Tekst z Dziejów.” (Dz 1:1).")
        self.assertNotIn("BIB002", [issue.code for issue in errors(self.validate())])

    def test_wrong_direct_biblical_quote_is_rejected(self):
        self.fixture.write_document("„To nie jest ten tekst.” (2Tm 2:1).")
        self.assertIn("BIB002", [issue.code for issue in errors(self.validate())])

    def test_wrong_attributed_biblical_quote_is_rejected(self):
        self.fixture.write_document("„To nie jest ten tekst”, jak mówi 2Tm 2:1.")
        self.assertIn("BIB002", [issue.code for issue in errors(self.validate())])

    def test_unanchored_quote_outside_passage_requires_review(self):
        self.fixture.write_document("Fraza „To nie jest ten tekst” wymaga sprawdzenia.")
        self.assertIn("DOC102", [issue.code for issue in self.validate()])

    def test_invented_commentary_preamble_is_rejected(self):
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "> Wyciąg z głównego `Commentary.md`",
                "Dopisany komentarz.\n\n> Wyciąg z głównego `Commentary.md`",
            ),
            encoding="utf-8",
        )
        self.assertIn("COM002", [issue.code for issue in errors(self.validate())])

    def test_invented_blockquote_preamble_is_rejected(self):
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "> Wyciąg z głównego `Commentary.md` dotyczący 2Tm 2,1–2. "
                "Pominięcia oznaczono `[…]`.",
                "> Własna interpretacja autora.",
            ),
            encoding="utf-8",
        )
        self.assertIn("COM002", [issue.code for issue in errors(self.validate())])

    def test_ascii_omission_marker_is_rejected(self):
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("[…]", "[...]"),
            encoding="utf-8",
        )
        self.assertIn("COM002", [issue.code for issue in errors(self.validate())])

    def test_commentary_must_keep_source_content_beyond_heading(self):
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            "# Wyciąg z Commentary.md — 2Tm 2,1–2\n\n"
            "> Wyciąg z głównego `Commentary.md` dotyczący 2Tm 2,1–2. "
            "Pominięcia oznaczono `[…]`.\n\n"
            "### Jednostka (2 Tim 2:1–2)\n\n[…]\n",
            encoding="utf-8",
        )
        self.assertIn("COM001", [issue.code for issue in errors(self.validate())])

    def test_separator_is_allowed_only_between_selected_commentary_sections(self):
        source = (
            "### Pierwsza (2 Tim 2:1)\n\nTreść pierwsza.\n\n"
            "### Druga (2 Tim 2:2)\n\nTreść druga.\n"
        )
        self.fixture.commentary_source.write_text(source, encoding="utf-8")
        local = (
            "# Wyciąg z Commentary.md — 2Tm 2,1–2\n\n"
            "> Wyciąg z głównego `Commentary.md` dotyczący 2Tm 2,1–2. "
            "Pominięcia oznaczono `[…]`.\n\n"
            "### Pierwsza (2 Tim 2:1)\n\nTreść pierwsza.\n\n"
            "---\n\n"
            "### Druga (2 Tim 2:2)\n\nTreść druga.\n"
        )
        (self.fixture.fragment / "Commentary.md").write_text(local, encoding="utf-8")
        self.assertEqual(errors(self.validate()), [])

        (self.fixture.fragment / "Commentary.md").write_text(
            local.replace("Treść pierwsza.", "Treść\n\n---\n\npierwsza."),
            encoding="utf-8",
        )
        self.assertIn("COM002", [issue.code for issue in errors(self.validate())])

    def test_commentary_alias_is_propagated_to_validation(self):
        source_path = self.fixture.commentary_source
        local_path = self.fixture.fragment / "Commentary.md"
        source_path.write_text(
            source_path.read_text(encoding="utf-8").replace(
                "2 Tim 2:1–2", "Second Timothy 2:1–2"
            ),
            encoding="utf-8",
        )
        local_path.write_text(
            local_path.read_text(encoding="utf-8").replace(
                "2 Tim 2:1–2", "Second Timothy 2:1–2"
            ),
            encoding="utf-8",
        )
        self.assertIn("COM001", [issue.code for issue in errors(self.validate())])
        with_alias = qa.validate_fragment(
            self.fixture.root,
            self.fixture.fragment,
            commentary_alias="Second Timothy",
            commentary_path=source_path,
        )
        self.assertEqual(errors(with_alias), [])

    def test_text_before_first_section_is_rejected(self):
        path = self.fixture.fragment / "5w5.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "# 2Tm 2:1–2 — 5w5\n\n",
                "# 2Tm 2:1–2 — 5w5\n\nOsobny wstęp.\n\n",
            ),
            encoding="utf-8",
        )
        self.assertIn("DOC001", [issue.code for issue in errors(self.validate())])

    def test_section_three_rejects_extra_content(self):
        path = self.fixture.fragment / "5w5.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "**ORPS:** Pierwotni odbiorcy mieli odpowiedzieć wiernością.\n",
                "**ORPS:** Pierwotni odbiorcy mieli odpowiedzieć wiernością.\n\n"
                "Dodatkowe objaśnienie.\n",
            ),
            encoding="utf-8",
        )
        self.assertIn("DOC002", [issue.code for issue in errors(self.validate())])

    def test_multiline_gmf_and_abbreviation_form_one_sentence(self):
        path = self.fixture.fragment / "5w5.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "**GMF:** Autor przekazuje główną myśl fragmentu.",
                "**GMF:** Św. Paweł przekazuje główną\nmyśl fragmentu.",
            ),
            encoding="utf-8",
        )
        self.assertNotIn("DOC002", [issue.code for issue in errors(self.validate())])

    def test_gmf_rejects_unfinished_appendix_and_list_item(self):
        path = self.fixture.fragment / "5w5.md"
        original = path.read_text(encoding="utf-8")
        for replacement in (
            "**GMF:** Zdanie.\nDopisek bez kropki",
            "**GMF:** Zdanie.\n- Dopisek.",
        ):
            with self.subTest(replacement=replacement):
                path.write_text(
                    original.replace(
                        "**GMF:** Autor przekazuje główną myśl fragmentu.", replacement
                    ),
                    encoding="utf-8",
                )
                self.assertIn("DOC002", [issue.code for issue in errors(self.validate())])

    def test_additional_visible_directory_is_rejected(self):
        (self.fixture.fragment / "Plan").mkdir()
        self.assertIn("REF001", [issue.code for issue in errors(self.validate())])

    def test_more_than_900_words_is_rejected(self):
        self.fixture.write_document(" ".join(["słowo"] * 901))
        self.assertIn("DOC005", [issue.code for issue in errors(self.validate())])

    def test_study_outside_study_root_is_rejected(self):
        legacy = self.fixture.root / "2Tm" / self.fixture.fragment.name
        shutil.copytree(self.fixture.fragment, legacy)
        issues = errors(qa.validate_fragment(self.fixture.root, legacy))
        self.assertIn("REF001", [issue.code for issue in issues])
        self.assertNotIn("REF001", [issue.code for issue in errors(self.validate())])

    def test_repository_example_sources_pass_hard_gate(self):
        # Próbka przechowuje opracowanie jako DOCX i PDF, więc test obejmuje jej źródła.
        real = ROOT / "5w5" / "2Tm" / "2Tm 2,20-26"
        self.assertEqual(real.parent.parent, ROOT / qa.STUDY_ROOT)
        issues = []
        passage, verses, ordinals = qa.canonical_passage(ROOT, real, issues)
        self.assertIsNotNone(passage)
        qa.check_bible(real, passage, verses, issues)
        qa.check_commentary(real, passage, ordinals, issues, None, None)
        self.assertEqual(errors(issues), [])


if __name__ == "__main__":
    unittest.main()
