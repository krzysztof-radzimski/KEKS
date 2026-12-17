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
    DocxError,
    DocxParagraph,
    Issue,
    add,
    canonical_passage,
    check_bible,
    check_commentary,
    docx_paragraphs,
    one_line,
    read_docx,
    read_study_docx,
    study_docx_path,
)


SERMON_SUFFIX = " - Kazanie.docx"
QUOTE_REFERENCE_RE = re.compile(
    rf"[ \t]*\((?P<reference>{EXPLICIT_BIBLE_REFERENCE_RE.pattern})\)"
)
WORDS_PER_MINUTE = 145
# Akapity czytania: „17 Tekst wersetu” oraz „Rozdział 21” przy perykopie z kilku rozdziałów.
VERSE_LINE_RE = re.compile(r"\d+ \S")
CHAPTER_LINE_RE = re.compile(r"Rozdział \d+")
# Kazanie objaśnia tekst; te słowa zwykle zdradzają odwołanie do literatury albo ton wykładu.
LITERATURE_WORD_RE = re.compile(
    r"(?<!\w)(?:komentator|komentarz|egzeget|wykład(?!zin))\w*", re.IGNORECASE
)
# Zapowiedzi, etykiety nad własnymi zdaniami i pytania z gotową odpowiedzią osłabiają tok kazania.
META_COMMENTARY_RE = re.compile(
    r"(?<!\w)(?:zauważcie|spójrzmy|zobaczmy|pomyślcie|zapytajmy siebie|teraz dochodzimy"
    r"|mój wniosek|moim wnioskiem|wyciągam z tego wniosek|moje zastosowanie|moim zastosowaniem"
    r"|krok dalej|żeby nie przesadzić)(?!\w)"
    r"|\?[ \t]+(?:nie|tak)[.!]",
    re.IGNORECASE,
)
# Formułka na otwarcie odkłada moment, w którym słuchacz wchodzi w sprawę tekstu.
OPENING_FORMULA_RE = re.compile(r"(?:bracia i siostry|drodzy|kochani|umiłowani)(?!\w)", re.IGNORECASE)
# Metryka podaje autorów przed tytułem w kursywie: „Autor, *Tytuł*, …”.
SOURCE_AUTHORS_RE = re.compile(r"(?P<authors>[^*„”]+?),\s*\*")
AUTHOR_SPLIT_RE = re.compile(r"\s+(?:i|oraz|and)\s+|\s*[;&]\s*")
NAME_TOKEN_RE = re.compile(r"[^\W\d_][\w’'-]*")

Locate = Callable[[int], str]


def study_dir(root: Path, passage: object) -> Path:
    """Katalog 5w5 tego samego fragmentu: podstawa i źródła kazania."""
    return root / STUDY_ROOT / passage.book / passage.folder_reference


def read_outline(path: Path, issues: list[Issue]) -> str:
    if not path.is_file():
        add(issues, "BŁĄD", "SER001", f"brak pliku {path.name}")
        return ""
    markdown = path.read_text(encoding="utf-8")
    if not WORD_RE.search(MARKDOWN_HEADING_RE.sub("", markdown)):
        add(issues, "BŁĄD", "SER001", f"brak treści w {path.name}")
        return ""
    return markdown


def check_tagged_quotes(locate: Locate, text: str, bible: dict, issues: list[Issue]) -> None:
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
        if not quote.strip() or quote not in " ".join(verse for _, _, verse in verses):
            add(
                issues,
                "BŁĄD",
                "SER003",
                f"{location} – cytat nie jest znakowo zgodny z {reference} w Bible.json",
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
            add(
                issues,
                "BŁĄD",
                "SER004",
                f"{location} – proza wymienia autora wyciągu ({match.group()}); "
                "kazanie objaśnia tekst bez powoływania się na komentatorów",
            )
    for match in LITERATURE_WORD_RE.finditer(prose):
        location = locate(prose.count("\n", 0, match.start()) + 1)
        add(
            issues,
            "OSTRZEŻENIE",
            "SER005",
            f"{location} – słowo „{match.group()}”: kazanie nie referuje komentarzy "
            "i nie nazywa siebie wykładem",
        )


def check_spoken_style(
    locate: Locate, prose: str, introduction: list[tuple[int, str]], issues: list[Issue]
) -> None:
    for number, text in introduction:
        if OPENING_FORMULA_RE.match(text):
            add(
                issues,
                "OSTRZEŻENIE",
                "SER006",
                f"{locate(number)} – wprowadzenie zaczyna się formułką; zdanie ma od razu "
                "wprowadzić w sprawę tekstu",
            )
    for match in META_COMMENTARY_RE.finditer(prose):
        location = locate(prose.count("\n", 0, match.start()) + 1)
        add(
            issues,
            "OSTRZEŻENIE",
            "SER006",
            f"{location} – „{match.group().strip()}”: zapowiedź, etykieta albo pytanie "
            "z gotową odpowiedzią; tok ma wynikać z tekstu",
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
        lines.append(one_line(f"{verse} {text}"))
    return lines


def check_reading(
    name: str,
    texts: list[str],
    passage: object,
    verses: list[tuple[int, int, str]],
    issues: list[Issue],
) -> tuple[int | None, set[int], bool]:
    """Zwraca indeks akapitu „Czytanie”, indeksy akapitów czytania i zgodność z Bible.json."""
    positions = [index for index, text in enumerate(texts) if text == "Czytanie"]
    if len(positions) != 1:
        add(
            issues,
            "BŁĄD",
            "SER002",
            f"{name} wymaga jednego nagłówka „Czytanie” przed tekstem perykopy",
        )
        return None, set(), False

    reading: set[int] = set()
    actual: list[str] = []
    for index in range(positions[0] + 1, len(texts)):
        text = texts[index]
        if not text:
            continue
        if not (VERSE_LINE_RE.match(text) or CHAPTER_LINE_RE.fullmatch(text)):
            break
        reading.add(index)
        actual.append(text)
    matches = actual == expected_reading(passage, verses)
    if not matches:
        add(
            issues,
            "BŁĄD",
            "SER002",
            f"czytanie w {name} ma zawierać wyłącznie całą perykopę z Bible.json: akapit na "
            "werset z numerem na początku, a przy kilku rozdziałach akapit „Rozdział N” "
            "przed wersetami rozdziału",
        )
    return positions[0], reading, matches


def check_sermon(
    path: Path,
    passage: object,
    verses: list[tuple[int, int, str]],
    bible: dict,
    authors: list[str],
    issues: list[Issue],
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

    start, reading, reading_ok = check_reading(path.name, texts, passage, verses, issues)
    # Jeden wiersz na akapit, więc numer wiersza prozy jest numerem akapitu dokumentu.
    prose = "\n".join("" if index in reading else text for index, text in enumerate(texts))
    introduction = [
        (index + 1, text)
        for index, text in enumerate(texts[: start or 0])
        if text and not paragraphs[index].heading
    ]
    check_tagged_quotes(locate, prose, bible, issues)
    check_sources_in_prose(locate, prose, authors, issues)
    check_spoken_style(locate, prose, introduction, issues)

    spoken = "\n".join(
        text
        for index, text in enumerate(texts)
        if index not in reading and not paragraphs[index].heading
    )
    prose_words = len(WORD_RE.findall(EXPLICIT_BIBLE_REFERENCE_RE.sub("", spoken)))
    if not prose_words:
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
) -> tuple[list[Issue], int | None]:
    issues: list[Issue] = []
    passage, verses, ordinals = canonical_passage(root, fragment, issues)
    if passage is None:
        return issues, None
    base = study_dir(root, passage)
    if base.is_dir():
        check_bible(base, passage, verses, issues)
        check_commentary(base, passage, ordinals, issues, commentary, commentary_alias)
        read_study_docx(study_docx_path(base), issues)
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
    outline = read_outline(fragment / "szkielet.md", issues)
    check_tagged_quotes(lambda line: f"szkielet.md:{line}", outline, bible, issues)
    if phase == "outline":
        return issues, None

    word_count = check_sermon(
        fragment / f"{fragment.name}{SERMON_SUFFIX}",
        passage,
        verses,
        bible,
        source_authors(base / "Commentary.md"),
        issues,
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
    if args.export_text is not None and (args.phase or args.commentary):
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
            root, fragment, phase, args.commentary, args.commentary_alias
        )
    except (OSError, RuntimeError, UnicodeError) as exc:
        print(f"Błąd wykonania kontroli: {exc}", file=sys.stderr)
        return 2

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
