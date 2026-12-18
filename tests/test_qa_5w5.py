from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from docx_builder import STUDY_LABELS, paragraph, table, write_docx, write_study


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

TITLE = "Konspekt studium biblijnego – 2Tm 2:1–2"
VALID_ROWS = {
    "KONTEKST": ["Krótki kontekst fragmentu."],
    "STRUKTURA": ["ww. 1–2 – Autor przekazuje Tymoteuszowi polecenie."],
    "GŁÓWNE PRZESŁANIE": ["Autor przekazuje główną myśl fragmentu."],
    "OCZEKIWANA REAKCJA ODBIORCÓW": ["Pierwotni odbiorcy mieli odpowiedzieć wiernością."],
    "TEOLOGIA BIBLIJNA": ["Dz 1:1 – Fragment wpisuje się w przesłanie Biblii."],
    "ZASTOSOWANIE": ["Czy zachowujesz kierunek pierwotnej odpowiedzi?"],
}


def commentary(reference: str, priority: str = "3", names=("Mewa", "Kos", "Kruk")) -> str:
    sources = "".join(f"> Źródło – {name}, *List*, seria, s. 5, logosres:{name}.\n" for name in names)
    excerpts = "".join(f"## {name}, *List* (seria)\n\n### Wstęp\n\nWyciąg {name}.\n\n" for name in names)
    return (
        f"# Wyciąg z komentarza – {reference}\n\n{sources}"
        f"> Priority – {priority}\n> Pominięcia oznaczono `[…]`.\n\n{excerpts}"
    )


class QaFixture:
    def __init__(self, base: Path):
        self.root = base
        self.fragment = base / "5w5" / "2Tm" / "2Tm 2,1-2"
        self.fragment.mkdir(parents=True)
        bible = {
            "books": {
                "2Tm": {
                    "bnumber": 55,
                    "chapters": {"2": {"1": "Pierwszy werset.", "2": "Drugi werset."}},
                },
                "Dz": {"bnumber": 44, "chapters": {"1": {"1": "Tekst z Dziejów."}}},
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
        (self.fragment / "Commentary.md").write_text(commentary("2Tm 2,1–2"), encoding="utf-8")
        self.outline = base / "szkielet.md"
        self.study = self.fragment / "2Tm 2,1-2 - 5w5.docx"
        self.write_outline()
        self.write_study()

    def use_export(self):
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

    def write_outline(self, extra: str = "") -> None:
        document = f"""# 2Tm 2:1–2 — 5w5

## 1. Kontekst

- Krótki kontekst fragmentu.
> Źródło `Commentary.md › Kos › Wstęp`.

## 2. Struktura

- ww. 1–2 – Autor przekazuje polecenie.
> Związek poleceń w tekście.

## 3. GMF + ORPS

**GMF:** Autor przekazuje główną myśl fragmentu.

**ORPS:** Pierwotni odbiorcy mieli odpowiedzieć wiernością.

## 4. Teologia biblijna

- Dz 1:1 – Fragment wpisuje się w przesłanie Biblii.
> Uzasadnienie związku.

## 5. Zastosowanie

- Współczesny czytelnik zachowuje kierunek pierwotnej odpowiedzi. {extra}
> Różnica sytuacji odbiorców.
"""
        self.outline.write_text(document, encoding="utf-8")

    def replace_outline(self, old: str, new: str) -> None:
        text = self.outline.read_text(encoding="utf-8")
        assert old in text, old
        self.outline.write_text(text.replace(old, new), encoding="utf-8")

    def write_study(self, title: str = TITLE, **changes: list[str]) -> None:
        """Zmiany wierszy podaje się nazwami: context, structure, gmf, orps, theology, application."""
        keys = dict(zip(
            ("context", "structure", "gmf", "orps", "theology", "application"), STUDY_LABELS
        ))
        rows = dict(VALID_ROWS)
        for key, items in changes.items():
            rows[keys[key]] = items
        write_study(self.study, title, rows)


BOOK_NAME = "Drugi List św. Pawła do Tymoteusza"
BOOK_STRUCTURE = [
    "1:1–3 – Paweł przypomina Tymoteuszowi o jego powołaniu.",
    "2:1–2 – Paweł wzywa Tymoteusza do przekazania nauki wiernym ludziom.",
]


class BookFixture:
    """5w5 całej księgi: katalog 5w5/2Tm/2Tm z dwoma rozdziałami w Bible.json."""

    def __init__(self, base: Path):
        self.root = base
        self.fragment = base / "5w5" / "2Tm" / "2Tm"
        self.fragment.mkdir(parents=True)
        bible = {
            "books": {
                "2Tm": {
                    "bnumber": 55,
                    "bname": BOOK_NAME,
                    "chapters": {
                        "1": {"1": "Pierwszy.", "2": "Drugi.", "3": "Trzeci."},
                        "2": {"1": "Czwarty.", "2": "Piąty."},
                    },
                },
                "Dz": {"bnumber": 44, "chapters": {"1": {"1": "Tekst z Dziejów."}}},
            }
        }
        (base / "Bible.json").write_text(
            json.dumps(bible, ensure_ascii=False), encoding="utf-8"
        )
        loaded = qa.EXTRACTOR.load_bible(base / "Bible.json")
        passage, verses, _ = qa.EXTRACTOR.validate_and_collect(
            loaded, qa.EXTRACTOR.parse_passage("2Tm")
        )
        (self.fragment / "Bible.md").write_text(
            qa.EXTRACTOR.format_bible_markdown(passage, verses), encoding="utf-8"
        )
        (self.fragment / "Commentary.md").write_text(
            commentary("2Tm"),
            encoding="utf-8",
        )
        self.study = self.fragment / "2Tm - 5w5.docx"
        self.write_study()

    def write_study(self, title: str = BOOK_NAME, structure: list[str] | None = None) -> None:
        rows = dict(VALID_ROWS)
        rows["STRUKTURA"] = BOOK_STRUCTURE if structure is None else structure
        write_study(self.study, title, rows)


def errors(issues):
    return [issue for issue in issues if issue.level == "BŁĄD"]


def codes(issues):
    return [issue.code for issue in issues]


class QaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.fixture = QaFixture(Path(self.temp.name))

    def tearDown(self):
        self.temp.cleanup()

    def validate(self, phase: str = "final", **options):
        if phase == "outline":
            options.setdefault("document_path", self.fixture.outline)
        return qa.validate_fragment(
            self.fixture.root,
            self.fixture.fragment,
            phase=phase,
            **options,
        )

    def outline_errors(self, extra: str):
        self.fixture.write_outline(extra)
        return codes(errors(self.validate("outline")))

    # ------------------------------------------------------------ źródła

    def test_valid_fixture_has_no_hard_errors(self):
        for phase in ("sources", "outline", "final"):
            with self.subTest(phase=phase):
                self.assertEqual(errors(self.validate(phase)), [])

    def test_sources_phase_does_not_require_document(self):
        self.fixture.study.unlink()
        self.assertEqual(errors(self.validate("sources")), [])

    def test_archive_review_accepts_attribution_but_does_not_confirm_priority(self):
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
            (excerpt.replace(" — ", " – "), []),
            (excerpt.replace(" — ", " - "), ["REF002", "COM002"]),
            (
                excerpt.replace("Źródło — Komentarz testowy, sekcja 2Tm 2:1–2 (Logos).", "Źródło –  "),
                ["COM002"],
            ),
            (excerpt.replace("Źródło — Komentarz testowy", "Luźne notatki"), ["COM002"]),
            (excerpt.replace("\n[…]\n", "\n[...]\n"), ["COM003"]),
        ):
            with self.subTest(expected_codes=expected_codes):
                path.write_text(text, encoding="utf-8")
                issues = qa.validate_fragment(
                    self.fixture.root, self.fixture.fragment, phase="sources", archive_review=True
                )
                self.assertEqual(codes(errors(issues)), expected_codes)

    def test_changed_bible_text_is_rejected(self):
        path = self.fixture.fragment / "Bible.md"
        path.write_text(path.read_text(encoding="utf-8").replace("Pierwszy", "Zmieniony"), encoding="utf-8")
        self.assertIn("BIB001", codes(errors(self.validate())))

    def compare_export(self):
        return self.validate("sources", commentary_path=self.fixture.commentary_source)

    def test_priority_requires_distinct_named_excerpts_in_order(self):
        path = self.fixture.fragment / "Commentary.md"
        valid = commentary("2Tm 2,1–2")
        for text, code in (
            (valid.replace("> Priority – 3\n", ""), "COM004"),
            (valid.replace("> Priority – 3", "> Priority – 4"), "COM004"),
            (valid.replace("> Priority – 3", "> Priority – 2"), "COM004"),
            (valid.replace("Kruk", "Kos"), "COM004"),
            (valid.replace("Kruk, *", "Kos,*"), "COM004"),
            (valid.replace("## Kos,", "## Kruk,"), "COM005"),
            (valid.replace("Wyciąg Mewa.", "[…]"), "COM005"),
            (valid.replace("Wyciąg Mewa.", "[[uzupełnij]]"), "COM005"),
            (valid.replace("Wyciąg Mewa.", "TODO\n\n[…]"), "COM005"),
            (valid.replace("Wyciąg Mewa.", "<!--\nWyciąg Mewa.\n-->"), "COM005"),
            (valid.replace("Wyciąg Mewa.", "<!-- brak tekstu -->"), "COM005"),
            (commentary("2Tm 2,1–2", "1 – Dostępny tylko jeden.", ("Kos",)), "COM004"),
        ):
            with self.subTest(text=text):
                path.write_text(text, encoding="utf-8")
                self.assertIn(code, codes(errors(self.validate("sources"))))

    def test_priority_shortage_needs_a_reason_and_review(self):
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(commentary("2Tm 2,1–2", "2 – Tylko dwa komentarze obejmują zakres."), encoding="utf-8")
        issues = self.validate("sources")
        self.assertEqual(errors(issues), [])
        self.assertIn("COM004", codes([i for i in issues if i.level == "RECENZJA"]))

    def test_preserves_nested_brackets_in_original_excerpts(self):
        path = self.fixture.fragment / "Commentary.md"
        text = commentary("2Tm 2,1–2").replace("Wyciąg Mewa.", "Tekst [uwaga [1]].")
        path.write_text(text, encoding="utf-8")
        self.assertEqual(errors(self.validate("sources")), [])

    def test_single_export_cannot_replace_the_final_sources(self):
        for phase in ("outline", "final", "sources"):
            with self.subTest(phase=phase):
                issues = self.validate(phase, archive_review=phase == "sources",
                                       commentary_path=self.fixture.commentary_source)
                self.assertIn("COM004", codes(errors(issues)))

    def test_archive_does_not_waive_malformed_declaration(self):
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(commentary("2Tm 2,1–2", "1"), encoding="utf-8")
        self.assertIn("COM004", codes(errors(self.validate("sources", archive_review=True))))

    def test_single_export_in_separate_draft_directory(self):
        self.fixture.use_export()
        draft = self.fixture.root / "draft" / "2Tm" / self.fixture.fragment.name
        shutil.copytree(self.fixture.fragment, draft)
        issues = qa.validate_fragment(self.fixture.root, draft, phase="sources",
                                      commentary_path=self.fixture.commentary_source)
        self.assertEqual(errors(issues), [])
        self.assertIn("COM004", codes(issues))

    def test_changed_commentary_text_is_rejected(self):
        self.fixture.use_export()
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(path.read_text(encoding="utf-8").replace("Trzecia", "Zmieniona"), encoding="utf-8")
        self.assertIn("COM002", codes(errors(self.compare_export())))

    def test_unmarked_terminal_commentary_cut_is_rejected(self):
        self.fixture.use_export()
        path = self.fixture.commentary_source
        path.write_text(
            path.read_text(encoding="utf-8") + "\nNieoznaczony dalszy materiał.\n",
            encoding="utf-8",
        )
        self.assertIn("COM003", codes(errors(self.compare_export())))

    def test_invented_commentary_preamble_is_rejected(self):
        self.fixture.use_export()
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "> Wyciąg z głównego `Commentary.md`",
                "Dopisany komentarz.\n\n> Wyciąg z głównego `Commentary.md`",
            ),
            encoding="utf-8",
        )
        self.assertIn("COM002", codes(errors(self.compare_export())))

    def test_invented_blockquote_preamble_is_rejected(self):
        self.fixture.use_export()
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "> Wyciąg z głównego `Commentary.md` dotyczący 2Tm 2,1–2. "
                "Pominięcia oznaczono `[…]`.",
                "> Własna interpretacja autora.",
            ),
            encoding="utf-8",
        )
        self.assertIn("COM002", codes(errors(self.compare_export())))

    def test_ascii_omission_marker_is_rejected(self):
        self.fixture.use_export()
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("[…]", "[...]"),
            encoding="utf-8",
        )
        self.assertIn("COM002", codes(errors(self.compare_export())))

    def test_commentary_must_keep_source_content_beyond_heading(self):
        self.fixture.use_export()
        path = self.fixture.fragment / "Commentary.md"
        path.write_text(
            "# Wyciąg z Commentary.md — 2Tm 2,1–2\n\n"
            "> Wyciąg z głównego `Commentary.md` dotyczący 2Tm 2,1–2. "
            "Pominięcia oznaczono `[…]`.\n\n"
            "### Jednostka (2 Tim 2:1–2)\n\n[…]\n",
            encoding="utf-8",
        )
        self.assertIn("COM001", codes(errors(self.compare_export())))

    def test_separator_is_allowed_only_between_selected_commentary_sections(self):
        self.fixture.use_export()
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
        self.assertEqual(errors(self.compare_export()), [])

        (self.fixture.fragment / "Commentary.md").write_text(
            local.replace("Treść pierwsza.", "Treść\n\n---\n\npierwsza."),
            encoding="utf-8",
        )
        self.assertIn("COM002", codes(errors(self.compare_export())))

    def test_commentary_alias_is_propagated_to_validation(self):
        self.fixture.use_export()
        source_path = self.fixture.commentary_source
        local_path = self.fixture.fragment / "Commentary.md"
        for path in (source_path, local_path):
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "2 Tim 2:1–2", "Second Timothy 2:1–2"
                ),
                encoding="utf-8",
            )
        self.assertIn("COM001", codes(errors(self.compare_export())))
        with_alias = qa.validate_fragment(
            self.fixture.root,
            self.fixture.fragment,
            phase="sources",
            commentary_alias="Second Timothy",
            commentary_path=source_path,
        )
        self.assertEqual(errors(with_alias), [])

    # ------------------------------------------------------------ katalog

    def test_additional_visible_directory_is_rejected(self):
        (self.fixture.fragment / "Plan").mkdir()
        self.assertIn("REF001", codes(errors(self.validate())))

    def test_markdown_and_pdf_studies_are_not_part_of_the_directory(self):
        for name in ("5w5.md", "5w5.pdf"):
            with self.subTest(name=name):
                extra = self.fixture.fragment / name
                extra.write_text("dawny format", encoding="utf-8")
                self.assertIn("REF001", codes(errors(self.validate("sources"))))
                extra.unlink()

    def test_matching_archive_pdf_does_not_block_study(self):
        self.fixture.study.with_suffix(".pdf").touch()
        self.assertEqual(errors(self.validate()), [])
        self.fixture.study.unlink()
        self.assertIn("REF001", codes(errors(self.validate("sources"))))

    def test_word_lock_file_is_ignored(self):
        (self.fixture.fragment / "~$1,1-2 - 5w5.docx").write_bytes(b"lock")
        self.assertNotIn("REF001", codes(errors(self.validate())))

    def test_study_outside_study_root_is_rejected(self):
        legacy = self.fixture.root / "2Tm" / self.fixture.fragment.name
        shutil.copytree(self.fixture.fragment, legacy)
        issues = errors(qa.validate_fragment(self.fixture.root, legacy))
        self.assertIn("REF001", codes(issues))
        self.assertNotIn("REF001", codes(errors(self.validate())))

    # ------------------------------------------------------------ szkielet Markdown

    def test_outline_phase_requires_a_working_document(self):
        issues = qa.validate_fragment(
            self.fixture.root, self.fixture.fragment, phase="outline"
        )
        self.assertIn("DOC001", codes(errors(issues)))

    def test_outline_does_not_read_or_change_the_study_docx(self):
        self.fixture.study.unlink()
        self.assertEqual(errors(self.validate("outline")), [])
        self.assertFalse(self.fixture.study.exists())

    def test_notes_cannot_replace_contents_or_cover_missing_verses(self):
        for old, new, code in (
            ("- Krótki kontekst fragmentu.", "> Tylko notatka.", "DOC001"),
            ("Krótki kontekst fragmentu.", "Tu miał być opis sytuacji.", "DOC001"),
            ("Krótki kontekst fragmentu.", "<okoliczności istotne dla lektury>", "DOC001"),
            ("Krótki kontekst fragmentu.", "<!-- pominięto -->", "DOC001"),
            ("> Związek poleceń w tekście.", "", "DOC007"),
            ("ww. 1–2 –", "w. 2 –", "DOC108"),
            ("ww. 1–2 –", "ww. 1-2 –", "DOC003"),
            ("ww. 1–2 –", "ww. 1–2 – Pierwszy.\n- w. 2 –", "DOC108"),
            ("ww. 1–2 –", "", "DOC106"),
        ):
            with self.subTest(new=new):
                self.fixture.write_outline()
                self.fixture.replace_outline(old, new)
                self.assertIn(code, codes(errors(self.validate("outline"))))

    def test_missing_section_is_rejected(self):
        self.fixture.replace_outline("## 5. Zastosowanie", "### Zastosowanie")
        self.assertIn("DOC001", codes(errors(self.validate("outline"))))

    def test_text_before_first_section_is_rejected(self):
        self.fixture.replace_outline(
            "# 2Tm 2:1–2 — 5w5\n\n", "# 2Tm 2:1–2 — 5w5\n\nOsobny wstęp.\n\n"
        )
        self.assertIn("DOC001", codes(errors(self.validate("outline"))))

    def test_section_three_rejects_extra_content(self):
        self.fixture.replace_outline(
            "**ORPS:** Pierwotni odbiorcy mieli odpowiedzieć wiernością.\n",
            "**ORPS:** Pierwotni odbiorcy mieli odpowiedzieć wiernością.\n\n"
            "Dodatkowe objaśnienie.\n",
        )
        self.assertIn("DOC002", codes(errors(self.validate("outline"))))

    def test_multiline_gmf_and_abbreviation_form_one_sentence(self):
        self.fixture.replace_outline(
            "**GMF:** Autor przekazuje główną myśl fragmentu.",
            "**GMF:** Św. Paweł przekazuje główną\nmyśl fragmentu.",
        )
        self.assertNotIn("DOC002", codes(errors(self.validate("outline"))))

    def test_sentence_heuristic_distinguishes_a_quoted_question_from_a_second_sentence(self):
        self.assertEqual(qa.sentence_count("Pytanie „Czy mnie kochasz?” odsłania stan serca człowieka."), 1)
        self.assertEqual(qa.sentence_count("Bóg uzdrawia. „Zaufaj Mu!”"), 2)

    def test_gmf_rejects_unfinished_appendix_and_list_item(self):
        original = self.fixture.outline.read_text(encoding="utf-8")
        for replacement in (
            "**GMF:** Zdanie.\nDopisek bez kropki",
            "**GMF:** Zdanie.\n- Dopisek.",
        ):
            with self.subTest(replacement=replacement):
                self.fixture.outline.write_text(
                    original.replace(
                        "**GMF:** Autor przekazuje główną myśl fragmentu.", replacement
                    ),
                    encoding="utf-8",
                )
                self.assertIn("DOC002", codes(errors(self.validate("outline"))))

    def test_reference_with_comma_is_rejected(self):
        self.assertIn("DOC003", self.outline_errors("Porównaj 2Tm 2,1–2."))

    def test_decimal_number_is_not_treated_as_comma_reference(self):
        self.assertNotIn("DOC003", self.outline_errors("Sytuacja trwała około 2,5 roku."))

    def test_nonexistent_references_and_book_abbreviations_are_rejected(self):
        for extra in (
            "Porównaj 2Tm 2:99.",
            "Porównaj 2:99.",
            "Porównaj Dz 1:1; 2:1.",
            "Porównaj 2Tn 2:1.",
            "Porównaj Qq 2:1.",
        ):
            with self.subTest(extra=extra):
                self.assertIn("DOC004", self.outline_errors(extra))

    def test_compact_verse_lists_are_fully_validated(self):
        self.assertNotIn("DOC004", self.outline_errors("Porównaj 2Tm 2:1.2."))
        for reference in ("2Tm 2:1.99–100", "2Tm 2:1; 99–100"):
            with self.subTest(reference=reference):
                self.assertIn("DOC004", self.outline_errors(f"Porównaj {reference}."))
        self.assertIn("DOC003", self.outline_errors("Porównaj 2Tm 2:1.1-2."))

    def test_reference_format_rejects_wrong_dash_and_verse_suffix(self):
        for reference in (
            "2Tm 2:1-2",
            "2Tm 2:1—2",
            "2Tm 2:1a",
            "2Tm 2:1 – 2",
            "2Tm 2:1–2–99",
        ):
            with self.subTest(reference=reference):
                self.assertIn("DOC003", self.outline_errors(f"Porównaj {reference}."))

    def test_biblical_quotes_are_checked_against_bible_json(self):
        for extra, expected in (
            ("„Pierwszy werset.” (2Tm 2:1).", False),
            ("„Tekst z Dziejów.” (Dz 1:1).", False),
            ("„To nie jest ten tekst.” (2Tm 2:1).", True),
            ("„To nie jest ten tekst”, jak mówi 2Tm 2:1.", True),
        ):
            with self.subTest(extra=extra):
                self.assertEqual("BIB002" in self.outline_errors(extra), expected)

    def test_anchor_in_backticks_is_not_a_bible_reference(self):
        anchor = "Kotwica `Commentary.md › Towner › A. Timothy (2 Tim 2:14–26)`."
        self.assertNotIn("DOC004", self.outline_errors(anchor))
        self.assertIn("DOC004", self.outline_errors(anchor.replace("`", "")))

    def test_unanchored_quote_outside_passage_requires_review(self):
        self.fixture.write_outline("Fraza „To nie jest ten tekst” wymaga sprawdzenia.")
        self.assertIn("DOC102", codes(self.validate("outline")))

    # ------------------------------------------------------------ konspekt DOCX

    def test_final_phase_requires_a_readable_study_docx(self):
        self.fixture.study.unlink()
        self.assertIn("DOC001", codes(errors(self.validate())))
        self.assertEqual(errors(self.validate("outline")), [])

        self.fixture.study.write_text("# 5w5", encoding="utf-8")
        self.assertIn("DOC001", codes(errors(self.validate())))

    def test_title_names_the_passage_and_may_add_its_traditional_name(self):
        for title, expected in (
            (TITLE, False),
            (TITLE + " (Benedictus)", False),
            ("Konspekt studium biblijnego – 2Tm 2:1", True),
            ("2Tm 2:1–2 — 5w5", True),
        ):
            with self.subTest(title=title):
                self.fixture.write_study(title=title)
                self.assertEqual("REF002" in codes(errors(self.validate())), expected)

    def test_table_needs_six_labelled_rows_in_order(self):
        rows = dict(VALID_ROWS)
        del rows["OCZEKIWANA REAKCJA ODBIORCÓW"]
        write_study(self.fixture.study, TITLE, rows)
        self.assertIn("DOC001", codes(errors(self.validate())))

        swapped = dict(reversed(list(VALID_ROWS.items())))
        write_study(self.fixture.study, TITLE, swapped)
        self.assertIn("DOC001", codes(errors(self.validate())))

    def test_text_outside_title_and_table_is_rejected(self):
        write_docx(
            self.fixture.study,
            [
                paragraph(TITLE),
                paragraph("Osobny wstęp."),
                table(list(VALID_ROWS.items())),
            ],
        )
        self.assertIn("DOC001", codes(errors(self.validate())))

    def test_template_markers_and_empty_rows_are_rejected(self):
        self.fixture.write_study(
            title="Konspekt studium biblijnego – [[ODNOŚNIK]]", theology=[]
        )
        messages = [issue.message for issue in errors(self.validate())]
        self.assertTrue(any("[[" in message for message in messages), messages)
        self.assertTrue(any("TEOLOGIA BIBLIJNA jest pusty" in message for message in messages))

    def test_gmf_and_orps_rows_are_single_sentences(self):
        for change in (
            {"gmf": ["Pierwsze zdanie.", "Drugi akapit."]},
            {"gmf": ["Pierwsze zdanie. Drugie zdanie."]},
            {"orps": ["Reakcja bez kropki"]},
        ):
            with self.subTest(change=change):
                self.fixture.write_study(**change)
                self.assertIn("DOC002", codes(errors(self.validate())))

    def test_docx_references_and_quotes_are_checked(self):
        self.fixture.write_study(context=["Porównaj 2Tm 2,1–2."])
        self.assertIn("DOC003", codes(errors(self.validate())))
        self.fixture.write_study(context=["Paweł pisze: „To nie jest ten tekst.” (2Tm 2:1)."])
        self.assertIn("BIB002", codes(errors(self.validate())))
        for space in ("  ", "\u00a0", "\u202f"):
            with self.subTest(space=space):
                self.fixture.write_study(context=[f"„Pierwszy{space}werset.”\u00a0(2Tm 2:1)."])
                issues = [i for i in errors(self.validate()) if i.code == "BIB002"]
                self.assertEqual(len(issues), 1)
                self.assertIn("tylko odstępów", issues[0].message)

    def test_empty_explanation_after_reference_is_an_error(self):
        for value in ("Dz 1:1", "Dz 1:1 – ", "Dz 1:1 – TODO", "Dz 1:1 – <co ten związek wyjaśnia>"):
            with self.subTest(value=value):
                self.fixture.write_study(theology=[value])
                self.assertIn("DOC107", codes(errors(self.validate())))

    def test_structure_range_uses_en_dash(self):
        for invalid_range in ("1-2", "1—2", "1 – 2", "1 –2", "1– 2"):
            with self.subTest(invalid_range=invalid_range):
                self.fixture.write_study(
                    structure=[f"ww. {invalid_range} – Autor przekazuje polecenie."]
                )
                self.assertIn("DOC003", codes(errors(self.validate())))

    def test_structure_checks_each_body_without_counting_leads_notes_or_other_rows(self):
        first = "w. 1 – Św. Paweł umacnia Tymoteusza. Podstawą jest łaska."
        second = "w. 2 – Powierzoną naukę mają przekazać inni (por. 2:1). „Tekst z Dziejów.” (Dz 1:1)."
        detail = "Pierwsze zdanie. Drugie zdanie. Trzecie zdanie."
        self.fixture.replace_outline(
            "- ww. 1–2 – Autor przekazuje polecenie.", f"- {first}\n- {second}\n> {detail}"
        )
        self.fixture.write_study(structure=[first, second], context=[detail], application=[detail])
        for phase in ("outline", "final"):
            with self.subTest(phase=phase):
                self.assertEqual(errors(self.validate(phase)), [])

    def test_structure_rejects_third_sentence_or_unfinished_text_before_and_after_docx(self):
        original = self.fixture.outline.read_text(encoding="utf-8")
        for body in (
            "Paweł naucza. Co dalej? Tymoteusz ma tę naukę przekazać.",
            "Paweł naucza. 2Tm 2:1 mówi o łasce. Tymoteusz ma przekazać naukę.",
            "Przekazanie nauki",
            "Paweł naucza. Tymoteusz słucha. Dalszy ciąg bez kropki",
        ):
            self.fixture.outline.write_text(
                original.replace("Autor przekazuje polecenie.", body), encoding="utf-8"
            )
            self.fixture.write_study(structure=["ww. 1–2 – " + body])
            for phase in ("outline", "final"):
                with self.subTest(body=body, phase=phase):
                    issues = errors(self.validate(phase))
                    self.assertEqual(codes(issues), ["DOC109"])
                    self.assertIn("ww. 1–2", issues[0].message)

    def test_item_separators_preserve_coverage_checks(self):
        for dash in ("–", "—"):
            with self.subTest(dash=dash):
                self.fixture.write_study(
                    structure=[f"w. 1 {dash} Autor przekazuje polecenie."],
                    theology=[f"2Tm 2:1 {dash} Pierwszy punkt.", f"Dz 1:1 {dash} Drugi punkt."],
                )
                found = set(codes(self.validate()))
                self.assertFalse({"DOC106", "DOC107"} & found)
                self.assertIn("DOC108", found)

    def test_structure_covers_the_passage_in_order(self):
        for structure, expected in (
            (["w. 1 — Autor przekazuje polecenie.", "w. 2 — Autor je uzasadnia."], False),
            (["w. 1 — Autor przekazuje polecenie."], True),
            (["ww. 1–2 — Autor przekazuje polecenie.", "w. 2 — Autor je uzasadnia."], True),
            (["w. 2 — Autor uzasadnia polecenie.", "w. 1 — Autor je przekazuje."], True),
            (["ww. 1–3 — Autor przekazuje polecenie."], True),
        ):
            with self.subTest(structure=structure):
                self.fixture.write_study(structure=structure)
                self.assertEqual("DOC108" in codes(errors(self.validate())), expected)

    def test_theology_can_follow_argument_or_canonical_order(self):
        self.fixture.write_study(
            theology=[
                "2Tm 2:1 — Pierwszy punkt mówi o nadziei.",
                "Dz 1:1 — Drugi punkt mówi o świadectwie.",
            ]
        )
        self.assertEqual(errors(self.validate()), [])
        self.fixture.write_study(
            theology=[
                "Dz 1:1 — Pierwszy punkt mówi o świadectwie.",
                "2Tm 2:1 — Drugi punkt mówi o nadziei.",
            ]
        )
        self.assertNotIn("DOC006", codes(self.validate()))

    def test_one_application_in_a_passage_is_reviewed_without_a_quota(self):
        for phase in ("sources", "outline", "final"):
            with self.subTest(phase=phase):
                issues = self.validate(phase)
                self.assertEqual(errors(issues), [])
                reviews = [i.code for i in issues if i.level == "RECENZJA"]
                self.assertEqual(reviews.count("SEM003"), int(phase != "sources"))

    def test_item_shapes_are_flagged_for_review(self):
        self.fixture.write_study(
            structure=["Autor przekazuje polecenie."],
            theology=["Dz 1:1 Brak pauzy po odnośniku."],
            application=["Bóg nadal wzywa. Czy odpowiadasz?"],
        )
        issues = self.validate()
        self.assertIn("DOC106", codes(errors(issues)))
        self.assertIn("DOC107", codes([i for i in issues if i.level == "RECENZJA"]))
        self.assertNotIn("DOC105", codes(issues))

    def test_form_follows_text_without_filler_or_question_quota(self):
        self.fixture.write_study(
            context=["Kto? Gdzie? Dlaczego?"],
            structure=["ww. 1–2 – Autor mówi. Następnie uzasadnia polecenie."],
            theology=["Dz 1:1 – Dwa zdania. Wyjaśniają powiązanie."],
            application=["Bóg nadal wzywa. Czy odpowiadasz?", "Możesz Mu zaufać."],
        )
        self.assertFalse([i for i in self.validate() if i.level != "RECENZJA"])

    def test_length_is_for_planning_not_a_word_quota(self):
        for long_form in (False, True):
            self.fixture.write_study(context=[" ".join(["słowo"] * 901)] if long_form else ["Krótko."])
            issues = self.validate()
            self.assertEqual(errors(issues), [])
            self.assertFalse({"DOC005", "DOC101", "DOC104"} & set(codes(issues)))
            self.assertEqual(issues, self.validate(allow_long=True))

    def test_export_outline_round_trips_through_outline_gate(self):
        self.fixture.write_study(
            title=TITLE + " (Nazwa)", context=["Kontekst księgi.", "Bliższy kontekst."]
        )
        target = Path(self.temp.name) / "baza.md"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(qa.export_study(self.fixture.root, self.fixture.fragment, target), 0)
            self.assertEqual(qa.export_study(self.fixture.root, self.fixture.fragment, target), 2)
        exported = target.read_text(encoding="utf-8")
        self.assertIn("- Bliższy kontekst.", exported)
        self.assertIn("**GMF:** Autor przekazuje główną myśl fragmentu.", exported)
        self.assertIn("DOC007", codes(errors(self.validate("outline", document_path=target))))
        self.assertEqual(errors(self.validate("outline", document_path=target, archive_review=True)), [])

    # ------------------------------------------------------------ pliki repozytorium

    def test_repository_archive_reports_unconfirmed_priority(self):
        real = ROOT / "5w5" / "2Tm" / "2Tm 2,20-26"
        self.assertEqual(real.parent.parent, ROOT / qa.STUDY_ROOT)
        issues = []
        passage, verses, ordinals = qa.canonical_passage(ROOT, real, issues)
        self.assertIsNotNone(passage)
        qa.check_bible(real, passage, verses, issues)
        qa.check_commentary(real, passage, ordinals, issues, None, None, archive_review=True)
        self.assertIn("COM004", codes(issues))
        self.assertEqual(errors(issues), [])

    def test_repository_study_docx_and_template_have_the_six_rows(self):
        real = ROOT / "5w5" / "2Tm" / "2Tm 2,20-26"
        for path in (qa.study_docx_path(real), ROOT / "tools" / "5w5.docx"):
            with self.subTest(path=path.name):
                issues = []
                study = qa.read_study_docx(path, issues)
                self.assertEqual(errors(issues), [])
                self.assertEqual(tuple(label for label, _ in study.rows), qa.STUDY_LABELS)
                self.assertTrue(study.title.startswith(qa.STUDY_TITLE_PREFIX))
        template = qa.read_study_docx(ROOT / "tools" / "5w5.docx", [])
        self.assertIn("[[", template.title)
        self.assertTrue(all(not paragraphs for _, paragraphs in template.rows))



class WholeBookQaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.fixture = BookFixture(Path(self.temp.name))

    def tearDown(self):
        self.temp.cleanup()

    def validate(self, phase: str = "final", **options):
        return qa.validate_fragment(
            self.fixture.root, self.fixture.fragment, phase=phase, **options
        )

    def test_book_directory_names_the_whole_book(self):
        passage, verses, _ = qa.canonical_passage(self.fixture.root, self.fixture.fragment, [])
        self.assertTrue(passage.whole_book)
        self.assertEqual(len(verses), 5)
        misplaced = self.fixture.root / "5w5" / "Dz" / "2Tm"
        misplaced.mkdir(parents=True)
        issues = []
        qa.canonical_passage(self.fixture.root, misplaced, issues)
        self.assertIn("REF001", codes(errors(issues)))

    def test_valid_book_study_passes_all_phases(self):
        outline = Path(self.temp.name) / "szkielet.md"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(qa.export_study(self.fixture.root, self.fixture.fragment, outline), 0)
        self.assertTrue(outline.read_text(encoding="utf-8").startswith("# 2Tm – 5w5\n"))
        for phase, options in (
            ("sources", {}),
            ("outline", {"document_path": outline, "archive_review": True}),
            ("final", {}),
        ):
            with self.subTest(phase=phase):
                issues = self.validate(phase, **options)
                self.assertEqual(errors(issues), [])
                self.assertFalse({"DOC106", "DOC107", "DOC108"} & set(codes(issues)))

    def book_outline(self) -> str:
        study = qa.read_study_docx(self.fixture.study, [])
        passage, _, _ = qa.canonical_passage(self.fixture.root, self.fixture.fragment, [])
        text = qa.export_outline(study, passage)
        for label in ("1. Kontekst", "2. Struktura", "4. Teologia biblijna", "5. Zastosowanie"):
            _, sections = qa.section_ranges(text)
            end = sections[label][1]
            text = text[:end] + "> Obserwacja z lektury.\n\n" + text[end:]
        return text

    def test_book_review_asks_for_context_without_other_rows(self):
        outline = self.fixture.root / "outline.md"
        outline.write_text(self.book_outline(), encoding="utf-8")
        for phase, options in (("outline", {"document_path": outline}), ("final", {})):
            with self.subTest(phase=phase):
                issues = self.validate(phase, **options)
                self.assertEqual(errors(issues), [])
                review, = [i for i in issues if i.code == "SEM002"]
                self.assertEqual(review.level, "RECENZJA")
                self.assertTrue(review.message.startswith("Z samych punktów Kontekstu"))
                self.assertIn("powód i cel pisania", review.message)
                self.assertIn("więź autora z adresatami", review.message)

    def test_book_review_distinguishes_the_message_from_a_supporting_argument(self):
        outline = self.fixture.root / "szkielet.md"
        outline.write_text(self.book_outline(), encoding="utf-8")
        for phase, options in (("outline", {"document_path": outline}), ("final", {})):
            with self.subTest(phase=phase):
                issues = self.validate(phase, **options)
                self.assertEqual(errors(issues), [])
                review, = [i for i in issues if i.code == "SEM002"]
                self.assertEqual(review.level, "RECENZJA")
                self.assertIn("Przed lekturą GMF", review.message)
                self.assertIn("cel księgi", review.message)
                self.assertIn("przesłanie od argumentu", review.message)
                self.assertIn("najtrudniejszej", review.message)
                self.assertIn("GMF wynika ze Struktury", review.message)
                self.assertIn("ORPS wynika z GMF", review.message)

    def test_book_review_checks_breadth_even_with_multiple_applications(self):
        rows = dict(VALID_ROWS)
        rows["STRUKTURA"] = BOOK_STRUCTURE
        rows["ZASTOSOWANIE"] = ["Kogo będziesz uczyć?", "Komu przekażesz naukę?"]
        write_study(self.fixture.study, BOOK_NAME, rows)
        outline = self.fixture.root / "szkielet.md"
        outline.write_text(self.book_outline(), encoding="utf-8")
        for phase, options in (("outline", {"document_path": outline}), ("final", {})):
            with self.subTest(phase=phase):
                issues = self.validate(phase, **options)
                self.assertEqual(errors(issues), [])
                review, = [i for i in issues if i.code == "SEM003"]
                self.assertEqual(review.level, "RECENZJA")
                self.assertIn("wątki księgi", review.message)
                self.assertIn("zastosowania", review.message)

    def test_book_outline_covers_every_chapter_even_before_docx(self):
        target = self.fixture.root / "book.md"
        text = self.book_outline()
        self.fixture.study.unlink()
        for first, second, code in (("1:1–2:1", "2:2", None), ("1:1–2", "2:1–2", "DOC108"),
                                    ("1:1–2:1", "2:1–2", "DOC108"), ("1:1–3", "2:2–1", "DOC108")):
            with self.subTest(first=first, second=second):
                current = text.replace("2:1–2 – ", second + " – ").replace("1:1–3 – ", first + " – ")
                target.write_text(current, encoding="utf-8")
                issues = errors(self.validate("outline", document_path=target))
                if code:
                    self.assertIn(code, codes(issues))
                else:
                    self.assertEqual(issues, [])
        target.write_text(text.replace("- " + BOOK_STRUCTURE[0], ""), encoding="utf-8")
        self.assertIn("DOC108", codes(errors(self.validate("outline", document_path=target))))

    def test_book_title_uses_the_full_book_name(self):
        self.assertNotIn("REF002", codes(self.validate()))
        for title in ("2Tm", "Konspekt studium biblijnego – 2Tm", BOOK_NAME + " (Dodatek)"):
            with self.subTest(title=title):
                self.fixture.write_study(title=title)
                for archive in (False, True):
                    self.assertIn("REF002", codes(errors(self.validate(archive_review=archive))))

    def test_prefixed_book_title_is_only_for_archive_review(self):
        self.fixture.write_study(title=f"Konspekt studium biblijnego – {BOOK_NAME}")
        for archive, level in ((False, "BŁĄD"), (True, "RECENZJA")):
            with self.subTest(archive=archive):
                issues = self.validate(archive_review=archive)
                issue, = [i for i in issues if i.code == "REF002"]
                self.assertEqual(issue.level, level)
                self.assertIn(BOOK_NAME, issue.message)
                self.assertNotIn(qa.STUDY_TITLE_PREFIX, issue.message)

    def test_book_structure_rejects_a_third_sentence_and_still_reports_gaps(self):
        first = "1:1–2 – Paweł dziękuje. Wspomina Tymoteusza."
        outline = self.fixture.root / "szkielet.md"
        for extra in ("", " Dodaje mu otuchy."):
            self.fixture.write_study(structure=[first + extra, BOOK_STRUCTURE[1]])
            outline.write_text(self.book_outline(), encoding="utf-8")
            for phase, options in (
                ("outline", {"document_path": outline}),
                ("final", {}),
            ):
                with self.subTest(phase=phase, extra=extra):
                    issues = errors(self.validate(phase, **options))
                    self.assertIn("DOC108", codes(issues))
                    self.assertEqual("DOC109" in codes(issues), bool(extra))

    def test_book_structure_uses_chapter_ranges_without_gaps(self):
        for structure, code in (
            (["ww. 1–3 — Paweł przypomina powołanie.", "2:1–2 — Paweł wzywa."], "DOC106"),
            (["1:1-3 — Paweł przypomina powołanie.", "2:1–2 — Paweł wzywa."], "DOC003"),
            (["1:1–2 — Paweł przypomina powołanie.", "2:1–2 — Paweł wzywa."], "DOC108"),
            (["1:1–2:1 — Paweł przypomina powołanie.", "2:1–2 — Paweł wzywa."], "DOC108"),
            (["1:1–3 — Paweł przypomina powołanie.", "2:1–3 — Paweł wzywa."], "DOC004"),
        ):
            with self.subTest(structure=structure):
                self.fixture.write_study(structure=structure)
                self.assertIn(code, codes(self.validate()))

    def test_commentary_export_comparison_is_for_passages_only(self):
        export = Path(self.temp.name) / "logos-export.md"
        export.write_text("# Komentarz\n\nTreść.\n", encoding="utf-8")
        issues = self.validate("sources", commentary_path=export)
        self.assertIn("COM001", codes(errors(issues)))


if __name__ == "__main__":
    unittest.main()
