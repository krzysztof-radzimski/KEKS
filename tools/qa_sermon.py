#!/usr/bin/env python3
"""Sprawdza podstawę 5w5, szkielet i DOCX kazania ekspozycyjnego."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Callable

from qa_5w5 import (
    EXPLICIT_BIBLE_REFERENCE_RE,
    EXTRACTOR,
    MARKDOWN_HEADING_RE,
    PROJECT_ROOT,
    SOURCE_LINE_RE,
    STUDY_ROOT,
    TEMPLATE_MARK_RE,
    WORD_RE,
    WORDS_PER_MINUTE,
    DocxError,
    DocxParagraph,
    Issue,
    add,
    canonical_passage,
    check_bible,
    check_commentary,
    check_sentence_field,
    docx_paragraphs,
    has_content,
    labeled_field,
    one_line,
    prose_reference,
    read_docx,
    read_filled_study,
    section_ranges,
    spacing_note,
    study_docx_path,
    visible_markdown,
)


SERMON_SUFFIX = " - Kazanie.docx"
QUOTE_REFERENCE_RE = re.compile(
    rf"[^\S\r\n]*\((?P<reference>{EXPLICIT_BIBLE_REFERENCE_RE.pattern})(?:,\s*(?P<version>[A-Z]{{2,}}))?\)"
)
ARCHIVE_READING_RE = re.compile(
    rf'„(?P<body>.+)”\s*\((?P<reference>{EXPLICIT_BIBLE_REFERENCE_RE.pattern}),\s*(?P<version>BW|EKU)\)\.?'
)
# Kazanie objaśnia tekst; te słowa zwykle zdradzają odwołanie do literatury albo ton wykładu.
LITERATURE_WORD_RE = re.compile(
    r"(?<!\w)(?:komentator|komentarz|egzeget|wykład(?!zin))\w*", re.IGNORECASE
)
# Metryka podaje autorów przed tytułem w kursywie: „Autor, *Tytuł*, …”.
SOURCE_AUTHORS_RE = re.compile(r"(?P<authors>[^*„”]+?),\s*\*")
AUTHOR_SPLIT_RE = re.compile(r"\s+(?:i|oraz|and)\s+|\s*[;&]\s*")
NAME_TOKEN_RE = re.compile(r"[^\W\d_][\w’'-]*")

Locate = Callable[[int], str]


def study_dir(root: Path, passage: object) -> Path:
    """Katalog 5w5 tego samego fragmentu: podstawa i źródła kazania."""
    return root / STUDY_ROOT / passage.book / passage.folder_reference


def read_outline(path: Path, passage: object, issues: list[Issue], archive_review: bool) -> str:
    if not path.is_file():
        add(issues, "BŁĄD", "SER001", f"brak pliku {path.name}")
        return ""
    markdown = visible_markdown(path.read_text(encoding="utf-8"))
    if not has_content(MARKDOWN_HEADING_RE.sub("", markdown)):
        add(issues, "BŁĄD", "SER001", f"brak treści w {path.name}")
        return ""
    if archive_review:
        add(issues, "RECENZJA", "SER009", "sprawdź plan, przesłanie, odpowiedź i źródła w zastanym układzie")
        return markdown
    title = f"# {prose_reference(passage)} – szkielet kazania"
    if markdown.splitlines()[0].strip().replace(" \u2014 ", " – ") != title:
        add(issues, "BŁĄD", "SER009", f"oczekiwany tytuł szkieletu to „{title}”")
    for label in ("Główna myśl kazania", "Planowana odpowiedź"):
        fields = labeled_field(markdown, label)
        if len(fields) != 1:
            add(issues, "BŁĄD", "SER009", f"wpisz jedno pole **{label}:** w szkielecie")
        else:
            check_sentence_field(label, fields[0][3], issues)
    titles, ranges = section_ranges(markdown)
    for label in ("Plan kazania", "Rejestr tez"):
        if titles.count(label) != 1:
            add(issues, "BŁĄD", "SER009", f"wpisz jedną sekcję ## {label} w szkielecie")
            continue
        start, end = ranges[label]
        if not has_content(MARKDOWN_HEADING_RE.sub("", markdown[start:end])):
            add(issues, "BŁĄD", "SER009", f"uzupełnij sekcję {label} w szkielecie")
    return markdown


def check_tagged_quotes(
    locate: Locate, text: str, bible: dict, issues: list[Issue], archive_review: bool
) -> None:
    openings: list[int] = []
    for mark in re.finditer(r"[„”]", text):
        if mark.group() == "„":
            openings.append(mark.start())
            continue
        if not openings:
            continue
        start = openings.pop()
        attribution = QUOTE_REFERENCE_RE.match(text, mark.end())
        if attribution is None:
            continue
        reference = attribution.group("reference")
        quote = text[start + 1 : mark.start()]
        location = locate(text.count("\n", 0, start) + 1)
        try:
            passage = EXTRACTOR.parse_passage(reference)
            _, verses, _ = EXTRACTOR.validate_and_collect(bible, passage)
        except EXTRACTOR.ExtractionError as exc:
            add(issues, "BŁĄD", "SER003", f"{location} – {reference} – {exc}")
            continue
        version = attribution.group("version")
        if version not in (None, "EIB") and quote.strip():
            add(
                issues, "RECENZJA" if archive_review else "BŁĄD", "SER008",
                f"{location} – {reference}, {version}. Nie zweryfikowano cytatu w tym przekładzie.",
            )
            continue
        source = " ".join(verse for _, _, verse in verses)
        if not quote.strip() or quote not in source:
            add(
                issues,
                "BŁĄD",
                "SER003",
                f"{location} – cytat nie jest znakowo zgodny z {reference} w Bible.json."
                + spacing_note(quote, source),
            )


def source_authors(commentary: Path) -> list[str]:
    """Zwraca nazwiska autorów z wierszy „Źródło” w preambule Commentary.md."""
    if not commentary.is_file():
        return []
    _, _, remainder = commentary.read_text(encoding="utf-8").partition("\n\n")
    preamble, _, _ = remainder.partition("\n\n")
    surnames: list[str] = []
    for line in preamble.splitlines():
        source = SOURCE_LINE_RE.fullmatch(line)
        if source is None:
            continue
        entry = SOURCE_AUTHORS_RE.match(source.group("details"))
        if entry is None:
            continue
        for person in AUTHOR_SPLIT_RE.split(entry.group("authors")):
            names = [
                token
                for token in NAME_TOKEN_RE.findall(person)
                if token[0].isupper() and len(token) >= 3
            ]
            if names and names[-1] not in surnames:
                surnames.append(names[-1])
    return surnames


def name_pattern(surname: str) -> re.Pattern[str]:
    # Rdzeń bez końcowej samogłoski obejmuje też odmianę, np. Fernando → Fernanda.
    stem = surname[:-1] if len(surname) > 4 and surname[-1].lower() in "aeiouy" else surname
    return re.compile(rf"(?<!\w){re.escape(stem)}\w*")


def check_sources_in_prose(
    locate: Locate, prose: str, authors: list[str], issues: list[Issue]
) -> None:
    for surname in authors:
        for match in name_pattern(surname).finditer(prose):
            location = locate(prose.count("\n", 0, match.start()) + 1)
            # To samo nazwisko lub jego rdzeń może oznaczać też postać biblijną.
            context = prose[max(0, match.start() - 60) : match.start()]
            attribution = re.search(r"\b(?:według|zdaniem|jak (?:pisze|twierdzi|zauważa))\s+$", context, re.I)
            explicit = attribution and (
                match.group() == surname or prose[match.end():].startswith(("’", "'"))
            )
            add(
                issues, "BŁĄD" if explicit else "RECENZJA", "SER004",
                f"{location} – sprawdź, czy „{match.group()}” to powołanie na autora wyciągu ({surname})",
            )
    for match in LITERATURE_WORD_RE.finditer(prose):
        location = locate(prose.count("\n", 0, match.start()) + 1)
        add(
            issues,
            "RECENZJA",
            "SER005",
            f"{location} – słowo „{match.group()}”: kazanie nie referuje komentarzy "
            "i nie nazywa siebie wykładem",
        )


def expected_reading(passage: object, verses: list[tuple[int, int, str]]) -> list[str]:
    """Akapity czytania odpowiadające Bible.md: werset z numerem, nagłówek rozdziału."""
    show_chapters = passage.start_chapter != passage.end_chapter
    lines: list[str] = []
    current: int | None = None
    for chapter, verse, text in verses:
        if show_chapters and chapter != current:
            lines.append(f"Rozdział {chapter}")
            current = chapter
        lines.append(f"{verse} {text}")
    return lines


def check_reading(
    name: str,
    texts: list[str],
    paragraphs: list[DocxParagraph],
    passage: object,
    verses: list[tuple[int, int, str]],
    issues: list[Issue],
    archive_review: bool,
) -> tuple[set[int], bool]:
    """Zwraca indeksy akapitów czytania i informację o potwierdzeniu tekstu EIB."""
    positions = [index for index, text in enumerate(texts) if text == "Czytanie"]
    if len(positions) != 1 or not paragraphs[positions[0]].heading:
        add(
            issues,
            "BŁĄD",
            "SER002",
            f"{name} wymaga jednego nagłówka „Czytanie” przed tekstem perykopy",
        )
        return set(), False

    start = positions[0] + 1
    end = next((i for i in range(start, len(texts)) if paragraphs[i].heading), len(texts))
    positions = [i for i in range(start, end) if texts[i]]
    actual = [texts[i] for i in positions]
    if archive_review:
        signed = ARCHIVE_READING_RE.fullmatch(" ".join(actual))
        if (
            signed and has_content(signed.group("body"))
            and signed.group("reference").replace("-", "–") == prose_reference(passage)
        ):
            add(
                issues, "RECENZJA", "SER008",
                f"czytanie {signed.group('version')} – podpis wskazuje {prose_reference(passage)}. "
                "Nie zweryfikowano brzmienia ani kompletności w tym przekładzie.",
            )
            return set(positions), False
    matches = [paragraphs[i].text for i in positions] == expected_reading(passage, verses)
    if not matches:
        add(
            issues,
            "BŁĄD",
            "SER002",
            f"czytanie w {name} ma zawierać wyłącznie całą perykopę z Bible.json: akapit na "
            "werset z numerem na początku, a przy kilku rozdziałach akapit „Rozdział N” "
            "przed wersetami rozdziału",
        )
    # Błędne czytanie nie może ukryć cytatów w dalszej prozie.
    return set(positions) if matches else set(), matches


def check_sermon(
    path: Path,
    passage: object,
    verses: list[tuple[int, int, str]],
    bible: dict,
    authors: list[str],
    issues: list[Issue],
    archive_review: bool,
) -> int | None:
    """Sprawdza DOCX kazania; zwraca liczbę słów z czytaniem albo None."""
    if not path.is_file():
        add(issues, "BŁĄD", "SER001", f"brak pliku {path.name}")
        return None
    try:
        paragraphs: list[DocxParagraph] = docx_paragraphs(read_docx(path))
    except DocxError as exc:
        add(issues, "BŁĄD", "SER001", str(exc))
        return None
    texts = [one_line(paragraph.text) for paragraph in paragraphs]
    if not any(WORD_RE.search(text) for text in texts):
        add(issues, "BŁĄD", "SER001", f"brak treści w {path.name}")
        return None
    if any(TEMPLATE_MARK_RE.search(text) for text in texts):
        add(issues, "BŁĄD", "SER001", f"{path.name} zawiera niewypełniony znacznik wzoru [[…]]")

    def locate(number: int) -> str:
        return f"{path.name}, akapit {number}"

    reading, reading_ok = check_reading(
        path.name, texts, paragraphs, passage, verses, issues, archive_review
    )
    # Jeden wiersz na akapit, więc numer wiersza prozy jest numerem akapitu dokumentu.
    prose = "\n".join(
        "" if index in reading else paragraph.text.replace("\n", " ")
        for index, paragraph in enumerate(paragraphs)
    )
    check_tagged_quotes(locate, prose, bible, issues, archive_review)
    check_sources_in_prose(locate, prose, authors, issues)
    add(issues, "RECENZJA", "SEM004", "oceń ton, rytm mowy i cel powtórzeń w kontekście całej perykopy")

    spoken = "\n".join(
        text
        for index, text in enumerate(texts)
        if index not in reading and not paragraphs[index].heading
    )
    prose_words = len(WORD_RE.findall(EXPLICIT_BIBLE_REFERENCE_RE.sub("", spoken)))
    if reading:
        after = "\n".join(
            p.text for p in paragraphs[max(reading) + 1:] if not p.heading
        )
        if not has_content(EXPLICIT_BIBLE_REFERENCE_RE.sub("", after)):
            add(issues, "BŁĄD", "SER001", "brak treści kazania po czytaniu")
    elif not prose_words:
        add(issues, "BŁĄD", "SER001", "brak tekstu kazania poza czytaniem")
    if not reading_ok:
        return None
    return prose_words + sum(len(WORD_RE.findall(verse)) for _, _, verse in verses)


def validate_fragment(
    root: Path,
    fragment: Path,
    phase: str,
    commentary: Path | None,
    commentary_alias: str | None,
    archive_review: bool = False,
) -> tuple[list[Issue], int | None]:
    issues: list[Issue] = []
    if commentary is not None and (phase != "sources" or archive_review):
        add(issues, "BŁĄD", "COM004", "pojedynczy eksport służy wyłącznie do porównania w fazie sources")
        return issues, None
    passage, verses, ordinals = canonical_passage(root, fragment, issues)
    if passage is None:
        return issues, None
    if passage.whole_book:
        add(issues, "BŁĄD", "REF001", "podstawą kazania jest 5w5 konkretnej perykopy")
        return issues, None
    base = study_dir(root, passage)
    if base.is_dir():
        check_bible(base, passage, verses, issues)
        check_commentary(base, passage, ordinals, issues, commentary, commentary_alias, archive_review)
        read_filled_study(study_docx_path(base), prose_reference(passage), issues)
    else:
        # Recenzja dawnego kazania może przebiec bez 5w5; nowe kazanie wymaga konspektu.
        add(
            issues,
            "BŁĄD",
            "SER007",
            f"brak opracowania {base.relative_to(root).as_posix()}; kazanie powstaje "
            "z dopracowanego 5w5 tego samego fragmentu",
        )
    if phase == "sources":
        return issues, None

    bible = EXTRACTOR.load_bible(root / "Bible.json")
    outline = read_outline(fragment / "szkielet.md", passage, issues, archive_review)
    check_tagged_quotes(lambda line: f"szkielet.md:{line}", outline, bible, issues, archive_review)
    if phase == "outline":
        return issues, None

    word_count = check_sermon(
        fragment / f"{fragment.name}{SERMON_SUFFIX}",
        passage,
        verses,
        bible,
        source_authors(base / "Commentary.md"),
        issues,
        archive_review,
    )
    return issues, word_count


def export_text(paragraphs: list[DocxParagraph]) -> str:
    """Tekst kazania do recenzji: nagłówki jako „## …”, pozostałe akapity bez zmian."""
    lines = []
    for paragraph in paragraphs:
        text = one_line(paragraph.text)
        if text:
            lines.append(f"## {text}" if paragraph.heading else text)
    return "\n\n".join(lines) + "\n"


def export_sermon(fragment: Path, target: Path) -> int:
    path = fragment / f"{fragment.name}{SERMON_SUFFIX}"
    try:
        paragraphs = docx_paragraphs(read_docx(path))
    except DocxError as exc:
        print(f"Błąd użycia: {exc}", file=sys.stderr)
        return 1
    target = target.resolve()
    if target.exists() or not target.parent.is_dir():
        print(f"Błąd użycia: {target} już istnieje albo nie ma jego katalogu", file=sys.stderr)
        return 2
    target.write_text(export_text(paragraphs), encoding="utf-8")
    print(f"Zapisano tekst kazania {path.name}: {target}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fragment", type=Path, help="Np. 'kazania/Jo/Jo 3,1-10'.")
    parser.add_argument(
        "--phase",
        choices=("sources", "outline", "final"),
        help="Zakres bramki: podstawa 5w5, szkielet albo DOCX kazania (domyślnie).",
    )
    parser.add_argument(
        "--archive-review", action="store_true",
        help="Diagnoza zastanej metryki, planu i podpisanego czytania BW lub EKU.",
    )
    parser.add_argument("--commentary", type=Path, help="Eksport do porównania wyciągu.")
    parser.add_argument("--commentary-alias", help="Dodatkowa nazwa księgi w eksporcie.")
    parser.add_argument(
        "--export-text",
        type=Path,
        help="Zapisz tekst DOCX kazania jako Markdown pod nową ścieżką i zakończ bez kontroli.",
    )
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.commentary_alias and args.commentary is None:
        parser.error("--commentary-alias wymaga opcji --commentary.")
    if args.commentary and (args.phase != "sources" or args.archive_review):
        parser.error("--commentary służy wyłącznie porównaniu jednego eksportu z --phase sources.")
    if args.export_text is not None and (args.phase or args.commentary or args.archive_review):
        parser.error("--export-text nie łączy się z opcjami kontroli.")
    phase = args.phase or "final"

    root = args.root.resolve()
    fragment = (root / args.fragment).resolve()
    if not fragment.is_dir() or fragment.parent.parent != root / "kazania":
        print(
            f"Błąd użycia: oczekiwano istniejącego katalogu kazania, otrzymano {fragment}",
            file=sys.stderr,
        )
        return 2
    if args.export_text is not None:
        return export_sermon(fragment, args.export_text)
    try:
        issues, word_count = validate_fragment(
            root, fragment, phase, args.commentary, args.commentary_alias, args.archive_review
        )
    except (OSError, RuntimeError, UnicodeError) as exc:
        print(f"Błąd wykonania kontroli: {exc}", file=sys.stderr)
        return 2

    if args.archive_review:
        print("Diagnoza archiwalna. Nie potwierdza gotowości nowego kazania.")
    for issue in issues:
        print(f"[{issue.level} {issue.code}] {issue.message}")
    errors = sum(issue.level == "BŁĄD" for issue in issues)
    if word_count is not None and not errors:
        minutes = f"{word_count / WORDS_PER_MINUTE:.1f}".replace(".", ",")
        print(f"Orientacyjna długość z czytaniem: {word_count} słów, około {minutes} min.")
    print(f"Kontrola mechaniczna ({phase}): {errors} błędów.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
