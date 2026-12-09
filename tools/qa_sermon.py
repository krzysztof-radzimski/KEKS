#!/usr/bin/env python3
"""Sprawdza źródła, czytanie i oznaczone cytaty kazania ekspozycyjnego."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from qa_5w5 import (
    EXPLICIT_BIBLE_REFERENCE_RE,
    EXTRACTOR,
    MARKDOWN_HEADING_RE,
    PROJECT_ROOT,
    WORD_RE,
    Issue,
    add,
    canonical_passage,
    check_bible,
    check_commentary,
    section_ranges,
)


QUOTE_REFERENCE_RE = re.compile(
    rf"[ \t]*\((?P<reference>{EXPLICIT_BIBLE_REFERENCE_RE.pattern})\)"
)
WORDS_PER_MINUTE = 145
SOURCE_PREFIX = "> Źródło — "
# Kazanie objaśnia tekst; te słowa zwykle zdradzają odwołanie do literatury albo ton wykładu.
LITERATURE_WORD_RE = re.compile(r"(?<!\w)(?:komentator|komentarz|egzeget|wykład)\w*", re.IGNORECASE)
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
# Wyrażenie nagłówka z qa_5w5 pochłania puste wiersze; tu nagłówek znika bez zmiany numeracji.
HEADING_LINE_RE = re.compile(r"^#{1,6}[ \t][^\n]*$", re.MULTILINE)
# Metryka podaje autorów przed tytułem w kursywie: „Autor, *Tytuł*, …”.
SOURCE_AUTHORS_RE = re.compile(r"(?P<authors>[^*„”]+?),\s*\*")
AUTHOR_SPLIT_RE = re.compile(r"\s+(?:i|oraz|and)\s+|\s*[;&]\s*")
NAME_TOKEN_RE = re.compile(r"[^\W\d_][\w’'-]*")


def read_document(path: Path, issues: list[Issue]) -> str:
    if not path.is_file():
        add(issues, "BŁĄD", "SER001", f"brak pliku {path.name}")
        return ""
    markdown = path.read_text(encoding="utf-8")
    if not WORD_RE.search(MARKDOWN_HEADING_RE.sub("", markdown)):
        add(issues, "BŁĄD", "SER001", f"brak treści w {path.name}")
        return ""
    return markdown


def check_tagged_quotes(
    label: str, markdown: str, bible: dict, issues: list[Issue]
) -> None:
    openings: list[int] = []
    for mark in re.finditer(r"[„”]", markdown):
        if mark.group() == "„":
            openings.append(mark.start())
            continue
        if not openings:
            continue
        start = openings.pop()
        attribution = QUOTE_REFERENCE_RE.match(markdown, mark.end())
        if attribution is None:
            continue
        reference = attribution.group("reference")
        quote = markdown[start + 1 : mark.start()]
        line = markdown.count("\n", 0, start) + 1
        location = f"{label}:{line}"
        try:
            passage = EXTRACTOR.parse_passage(reference)
            _, verses, _ = EXTRACTOR.validate_and_collect(bible, passage)
        except EXTRACTOR.ExtractionError as exc:
            add(issues, "BŁĄD", "SER003", f"{location} — {reference} — {exc}")
            continue
        if not quote.strip() or quote not in " ".join(verse for _, _, verse in verses):
            add(
                issues,
                "BŁĄD",
                "SER003",
                f"{location} — cytat nie jest znakowo zgodny z {reference} w Bible.json",
            )


def source_authors(fragment: Path) -> list[str]:
    """Zwraca nazwiska autorów z wierszy „Źródło” w preambule Commentary.md."""
    path = fragment / "Commentary.md"
    if not path.is_file():
        return []
    _, _, remainder = path.read_text(encoding="utf-8").partition("\n\n")
    preamble, _, _ = remainder.partition("\n\n")
    surnames: list[str] = []
    for line in preamble.splitlines():
        entry = SOURCE_AUTHORS_RE.match(line, len(SOURCE_PREFIX))
        if not line.startswith(SOURCE_PREFIX) or entry is None:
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
    label: str, prose: str, authors: list[str], issues: list[Issue]
) -> None:
    for surname in authors:
        for match in name_pattern(surname).finditer(prose):
            line = prose.count("\n", 0, match.start()) + 1
            add(
                issues,
                "BŁĄD",
                "SER004",
                f"{label}:{line} — proza wymienia autora wyciągu ({match.group()}); "
                "kazanie objaśnia tekst bez powoływania się na komentatorów",
            )
    for match in LITERATURE_WORD_RE.finditer(prose):
        line = prose.count("\n", 0, match.start()) + 1
        add(
            issues,
            "OSTRZEŻENIE",
            "SER005",
            f"{label}:{line} — słowo „{match.group()}”: kazanie nie referuje komentarzy "
            "i nie nazywa siebie wykładem",
        )


def check_spoken_style(label: str, prose: str, issues: list[Issue]) -> None:
    spoken = HEADING_LINE_RE.sub("", prose)
    first = re.search(r"\S", spoken)
    if first and OPENING_FORMULA_RE.match(spoken, first.start()):
        line = spoken.count("\n", 0, first.start()) + 1
        add(
            issues,
            "OSTRZEŻENIE",
            "SER006",
            f"{label}:{line} — kazanie zaczyna się formułką; pierwsze zdanie ma od razu "
            "wprowadzić w sprawę tekstu",
        )
    for match in META_COMMENTARY_RE.finditer(spoken):
        line = spoken.count("\n", 0, match.start()) + 1
        add(
            issues,
            "OSTRZEŻENIE",
            "SER006",
            f"{label}:{line} — „{match.group().strip()}”: zapowiedź, etykieta albo pytanie "
            "z gotową odpowiedzią; tok ma wynikać z tekstu",
        )


def check_reading(
    markdown: str,
    passage: object,
    verses: list[tuple[int, int, str]],
    issues: list[Issue],
) -> tuple[str, int | None]:
    headings, ranges = section_ranges(markdown)
    if headings.count("Czytanie") != 1:
        add(issues, "BŁĄD", "SER002", "Kazanie.md wymaga jednej sekcji ## Czytanie")
        return markdown, None

    start, end = ranges["Czytanie"]
    _, _, bible_text = EXTRACTOR.format_bible_markdown(passage, verses).split("\n\n", 2)
    expected = [f"> {line}" for line in bible_text.splitlines() if line.strip()]
    actual = [
        line for line in markdown[start:end].splitlines() if line.strip() not in {"", ">"}
    ]
    prose = markdown[:start] + "\n" * markdown.count("\n", start, end) + markdown[end:]
    if actual != expected:
        add(
            issues,
            "BŁĄD",
            "SER002",
            "sekcja Czytanie ma zawierać wyłącznie cały tekst perykopy z Bible.json "
            "w bloku cytatu, z numerami wersetów i nagłówkami rozdziałów z Bible.md",
        )
        return prose, None

    spoken_prose = EXPLICIT_BIBLE_REFERENCE_RE.sub("", MARKDOWN_HEADING_RE.sub("", prose))
    prose_words = len(WORD_RE.findall(spoken_prose))
    if not prose_words:
        add(issues, "BŁĄD", "SER001", "brak tekstu kazania poza czytaniem")
    reading_words = sum(len(WORD_RE.findall(verse)) for _, _, verse in verses)
    return prose, prose_words + reading_words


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
    check_bible(fragment, passage, verses, issues)
    check_commentary(fragment, passage, ordinals, issues, commentary, commentary_alias)
    if phase == "sources":
        return issues, None

    bible = EXTRACTOR.load_bible(root / "Bible.json")
    outline = read_document(fragment / "szkielet.md", issues)
    check_tagged_quotes("szkielet.md", outline, bible, issues)
    if phase == "outline":
        return issues, None

    sermon = read_document(fragment / "Kazanie.md", issues)
    if not sermon:
        return issues, None
    prose, word_count = check_reading(sermon, passage, verses, issues)
    check_tagged_quotes("Kazanie.md", prose, bible, issues)
    check_sources_in_prose("Kazanie.md", prose, source_authors(fragment), issues)
    check_spoken_style("Kazanie.md", prose, issues)
    return issues, word_count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fragment", type=Path, help="Np. 'kazania/Jo/Jo 3,1-10'.")
    parser.add_argument("--phase", choices=("sources", "outline", "final"), default="final")
    parser.add_argument("--commentary", type=Path, help="Eksport do porównania wyciągu.")
    parser.add_argument("--commentary-alias", help="Dodatkowa nazwa księgi w eksporcie.")
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.commentary_alias and args.commentary is None:
        parser.error("--commentary-alias wymaga opcji --commentary.")

    root = args.root.resolve()
    fragment = (root / args.fragment).resolve()
    if not fragment.is_dir() or fragment.parent.parent != root / "kazania":
        print(
            f"Błąd użycia: oczekiwano istniejącego katalogu kazania, otrzymano {fragment}",
            file=sys.stderr,
        )
        return 2
    try:
        issues, word_count = validate_fragment(
            root, fragment, args.phase, args.commentary, args.commentary_alias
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
    print(f"Kontrola mechaniczna ({args.phase}): {errors} błędów.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
