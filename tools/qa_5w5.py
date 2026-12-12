#!/usr/bin/env python3
"""Deterministyczna bramka jakości dla katalogu opracowania 5w5.

Skrypt sprawdza wyłącznie własności mechaniczne. Poprawność egzegezy,
adekwatność wyciągu komentarza i jakość zastosowania wymagają osobnej recenzji.
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType


PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXTRACTOR_PATH = (
    PROJECT_ROOT
    / ".agents"
    / "skills"
    / "extract-5w5-sources"
    / "scripts"
    / "extract_sources.py"
)

EXPECTED_SECTIONS = [
    "1. Kontekst",
    "2. Struktura",
    "3. GMF + ORPS",
    "4. Teologia biblijna",
    "5. Zastosowanie",
]

BOOK_TOKEN_RE = (
    r"(?:[1-3]\s*)?[A-ZĄĆĘŁŃÓŚŹŻ][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]*"
)
EXPLICIT_COMMA_REFERENCE_RE = re.compile(
    rf"(?<![\w])(?P<book>{BOOK_TOKEN_RE})\s+\d+,\d+"
)
EXPLICIT_BIBLE_REFERENCE_RE = re.compile(
    rf"(?<![\w])(?P<book>{BOOK_TOKEN_RE})\s+"
    r"(?P<sc>\d+):(?P<sv>\d+)(?P<sv_suffix>[a-z])?"
    r"(?:(?P<dash>[–—-])(?:(?P<ec>\d+):)?"
    r"(?P<ev>\d+)(?P<ev_suffix>[a-z])?)?"
)
IMPLICIT_BIBLE_REFERENCE_RE = re.compile(
    r"(?<![\w,:])(?P<sc>\d+):(?P<sv>\d+)(?P<sv_suffix>[a-z])?"
    r"(?:(?P<dash>[–—-])(?:(?P<ec>\d+):)?"
    r"(?P<ev>\d+)(?P<ev_suffix>[a-z])?)?"
)
COMPACT_VERSE_REFERENCE_RE = re.compile(
    r"(?P<separator>\.|;\s*)(?P<sv>\d+)(?P<sv_suffix>[a-z])?"
    r"(?:(?P<dash>[–—-])(?P<ev>\d+)(?P<ev_suffix>[a-z])?)?"
    r"(?=$|[\s,.;)\]}])"
)
NON_BOOK_REFERENCE_LEADS = {
    "do",
    "na",
    "od",
    "około",
    "po",
    "porównaj",
    "przy",
    "rozdział",
    "w",
    "werset",
    "z",
    "zobacz",
}
QUOTE_RE = re.compile(r"„([^„”]+)”")
MARKDOWN_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
OMISSION_RE = re.compile(r"(?m)^\s*\[…\]\s*$")
WORD_RE = re.compile(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+(?:[–-][0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+)*")


@dataclass(frozen=True)
class Issue:
    level: str
    code: str
    message: str


def load_extractor(path: Path = EXTRACTOR_PATH) -> ModuleType:
    spec = importlib.util.spec_from_file_location("_extract_5w5_sources", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Nie można załadować ekstraktora: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


EXTRACTOR = load_extractor()
# Opracowania 5w5 leżą w <korzeń>/5w5/<SKRÓT>/<SKRÓT rozdział,zakres>/.
STUDY_ROOT = EXTRACTOR.DEFAULT_OUTPUT_ROOT


def add(issues: list[Issue], level: str, code: str, message: str) -> None:
    issues.append(Issue(level, code, message))


def prose_reference(passage: object) -> str:
    return passage.folder_reference.replace(",", ":").replace("-", "–")


def count_words(markdown: str) -> int:
    return sum(
        len(line.split())
        for line in markdown.splitlines()
        if not line.lstrip().startswith("#")
    )


def sentence_count(text: str) -> int:
    """Ostrożna heurystyka dla krótkich pól GMF i ORPS."""
    protected = re.sub(
        r"\b(?:np|por|tj|tzn|m\.in|św|dr|ks|itd|itp|zob)\.",
        "",
        text,
        flags=re.I,
    )
    endings = re.findall(
        r"[.!?](?=(?:[”’\"')\]]*)?(?:\s+[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]|\s*$))",
        protected,
    )
    return len(endings)


def normalize_book(book: str) -> str:
    return book.replace(" ", "")


def raw_reference(book: str, match: re.Match[str]) -> str:
    sc, sv = match.group("sc"), match.group("sv")
    if match.group("ev"):
        ec = match.group("ec")
        ending = f"{ec},{match.group('ev')}" if ec else match.group("ev")
        return f"{book} {sc},{sv}-{ending}"
    return f"{book} {sc},{sv}"


def collect_reference(
    bible: dict,
    book: str,
    match: re.Match[str],
    issues: list[Issue],
) -> list[tuple[int, int, str]]:
    if match.group("sv_suffix") or match.group("ev_suffix"):
        add(
            issues,
            "BŁĄD",
            "DOC003",
            f"odnośnik '{match.group(0)}' używa nieobsługiwanego sufiksu wersetu",
        )
    if match.group("dash") and match.group("dash") != "–":
        add(
            issues,
            "BŁĄD",
            "DOC003",
            f"odnośnik '{match.group(0)}' powinien używać półpauzy w zakresie",
        )
    try:
        candidate = EXTRACTOR.parse_passage(raw_reference(book, match))
        _, verses, _ = EXTRACTOR.validate_and_collect(bible, candidate)
        return verses
    except EXTRACTOR.ExtractionError:
        add(
            issues,
            "BŁĄD",
            "DOC004",
            f"odnośnik '{match.group(0)}' nie wskazuje istniejącego zakresu w Bible.json",
        )
        return []


def check_reference_tail(
    markdown: str,
    match: re.Match[str],
    issues: list[Issue],
    reference_end: int | None = None,
) -> None:
    end = reference_end if reference_end is not None else match.end()
    tail = markdown[end : end + 24]
    if re.match(r"\s*[–—-]{1,2}\s*\d+(?::\d+)?(?=$|[.,;:)\]}])", tail):
        add(
            issues,
            "BŁĄD",
            "DOC003",
            f"odnośnik zaczynający się od '{markdown[match.start():end]}' ma nieprawidłowo "
            "zapisany albo wielokrotny zakres",
        )


def collect_compact_references(
    bible: dict,
    book: str,
    base_match: re.Match[str],
    markdown: str,
    issues: list[Issue],
) -> tuple[list[tuple[int, int, str]], int]:
    chapter = int(base_match.group("ec") or base_match.group("sc"))
    position = base_match.end()
    collected: list[tuple[int, int, str]] = []
    while compact := COMPACT_VERSE_REFERENCE_RE.match(markdown, position):
        start_verse = int(compact.group("sv"))
        end_verse = int(compact.group("ev") or compact.group("sv"))
        label = f"{book} {chapter}:{compact.group('sv')}"
        if compact.group("ev"):
            label += f"{compact.group('dash')}{compact.group('ev')}"
        if compact.group("sv_suffix") or compact.group("ev_suffix"):
            add(
                issues,
                "BŁĄD",
                "DOC003",
                f"odnośnik '{label}' używa nieobsługiwanego sufiksu wersetu",
            )
        if compact.group("dash") and compact.group("dash") != "–":
            add(
                issues,
                "BŁĄD",
                "DOC003",
                f"odnośnik '{label}' powinien używać półpauzy w zakresie",
            )
        candidate = EXTRACTOR.Passage(
            book, chapter, start_verse, chapter, end_verse
        )
        try:
            _, verses, _ = EXTRACTOR.validate_and_collect(bible, candidate)
            collected.extend(verses)
        except EXTRACTOR.ExtractionError:
            add(
                issues,
                "BŁĄD",
                "DOC004",
                f"odnośnik '{label}' nie wskazuje istniejącego zakresu w Bible.json",
            )
        position = compact.end()
    return collected, position


def canonical_passage(
    root: Path, fragment_dir: Path, issues: list[Issue]
) -> tuple[object | None, list[tuple[int, int, str]], dict[tuple[int, int], int]]:
    try:
        requested = EXTRACTOR.parse_passage(fragment_dir.name)
        bible = EXTRACTOR.load_bible(root / "Bible.json")
        passage, verses, ordinals = EXTRACTOR.validate_and_collect(bible, requested)
    except EXTRACTOR.ExtractionError as exc:
        add(issues, "BŁĄD", "REF001", str(exc))
        return None, [], {}

    if fragment_dir.name != passage.folder_reference:
        add(
            issues,
            "BŁĄD",
            "REF001",
            f"katalog ma nazwę '{fragment_dir.name}', oczekiwano "
            f"'{passage.folder_reference}'",
        )
    if fragment_dir.parent.name != passage.book:
        add(
            issues,
            "BŁĄD",
            "REF001",
            f"katalog fragmentu powinien leżeć w katalogu księgi '{passage.book}'",
        )
    return passage, verses, ordinals


def check_bible(
    fragment_dir: Path,
    passage: object,
    verses: list[tuple[int, int, str]],
    issues: list[Issue],
) -> None:
    path = fragment_dir / "Bible.md"
    if not path.is_file():
        add(issues, "BŁĄD", "BIB001", f"brak pliku {path}")
        return
    actual = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    expected = EXTRACTOR.format_bible_markdown(passage, verses)
    if actual != expected:
        add(
            issues,
            "BŁĄD",
            "BIB001",
            "Bible.md nie jest znakowo zgodny z zakresem w Bible.json",
        )


def check_commentary(
    fragment_dir: Path,
    passage: object,
    ordinals: dict[tuple[int, int], int],
    issues: list[Issue],
    source_path: Path | None,
    commentary_alias: str | None,
) -> None:
    local_path = fragment_dir / "Commentary.md"
    if not local_path.is_file():
        add(issues, "BŁĄD", "COM001", f"brak pliku {local_path}")
        return

    title, _, remainder = local_path.read_text(encoding="utf-8").partition("\n\n")
    preamble, _, body = remainder.partition("\n\n")
    expected_title = f"# Wyciąg z komentarza — {passage.display_reference}"
    legacy_title = f"# Wyciąg z Commentary.md — {passage.display_reference}"
    titles = {expected_title} if source_path is None else {expected_title, legacy_title}
    if title not in titles:
        add(
            issues,
            "BŁĄD",
            "REF002",
            f"tytuł Commentary.md powinien brzmieć dokładnie: {expected_title}",
        )

    attribution = "> Źródło — "
    preamble_lines = preamble.splitlines()
    has_attribution = (
        len(preamble_lines) >= 2
        and preamble_lines[-1] == "> Pominięcia oznaczono `[…]`."
        and all(
            line.startswith(attribution) and line[len(attribution) :].strip()
            for line in preamble_lines[:-1]
        )
    )
    if not any(
        line.strip()
        and not line.lstrip().startswith("#")
        and line.strip() not in {"---", "[…]", "[...]"}
        for line in body.splitlines()
    ):
        add(
            issues,
            "BŁĄD",
            "COM001",
            "lokalny Commentary.md nie zawiera treści źródłowej poza nagłówkami",
        )

    if source_path is None:
        if not has_attribution:
            add(
                issues,
                "BŁĄD",
                "COM002",
                "podaj źródło wyciągu w preambule Commentary.md",
            )
        if any(line.strip() == "[...]" for line in body.splitlines()):
            add(issues, "BŁĄD", "COM003", "pominięcia oznaczaj znakiem […]")
        return

    try:
        sections, source_lines = EXTRACTOR.locate_commentary_sections(
            source_path, passage, ordinals, commentary_alias
        )
    except EXTRACTOR.ExtractionError as exc:
        add(issues, "BŁĄD", "COM001", str(exc))
        return
    selected_source = "\n\n---\n\n".join(
        "".join(source_lines[item.start_line - 1 : item.end_line]).rstrip()
        for item in sections
    )
    draft = EXTRACTOR.format_commentary_markdown(passage, sections, source_lines)
    legacy_canonical = (
        f"> Wyciąg z głównego `Commentary.md` dotyczący "
        f"{passage.display_reference}. Pominięcia oznaczono `[…]`."
    )
    references = ", ".join(f"`{item.reference}`" for item in sections)
    line_ranges = ", ".join(
        f"{item.start_line}–{item.end_line}" for item in sections
    )
    legacy_excerpt = (
        f"> Wyciąg z sekcji {references} (wiersze {line_ranges} głównego "
        f"`Commentary.md`), ograniczony do materiału dotyczącego "
        f"{passage.display_reference} i niezbędnego kontekstu. "
        "Pominięcia oznaczono `[…]`."
    )
    legacy_draft = (
        "> Automatycznie wydobyta najmniejsza sekcja lub zestaw sekcji komentarza "
        f"obejmujących fragment: {references} (wiersze {line_ranges} głównego "
        "`Commentary.md`). Przed użyciem w opracowaniu "
        "należy ograniczyć ją do materiału bezpośrednio związanego z fragmentem."
    )
    allowed_preambles = {draft.split("\n\n", 2)[1]}
    if title == legacy_title:
        allowed_preambles.update({legacy_canonical, legacy_excerpt, legacy_draft})
    if not has_attribution and preamble not in allowed_preambles:
        add(
            issues,
            "BŁĄD",
            "COM002",
            "preambuła Commentary.md nie odpowiada szablonowi automatycznemu ani "
            "ustandaryzowanemu opisowi wyciągu",
        )

    cursor = 0
    kept_segments = 0
    markers = list(OMISSION_RE.finditer(body))
    starts_with_marker = bool(markers) and not body[: markers[0].start()].strip()
    ends_with_marker = bool(markers) and not body[markers[-1].end() :].strip()
    for raw_segment in OMISSION_RE.split(body):
        segment = raw_segment.strip("\n")
        if not segment.strip():
            continue
        position = selected_source.find(segment, cursor)
        if position < 0:
            add(
                issues,
                "BŁĄD",
                "COM002",
                "zachowany fragment Commentary.md nie występuje dosłownie "
                "i we właściwej kolejności w pliku źródłowym",
            )
            return
        if kept_segments == 0 and selected_source[:position].strip() and not starts_with_marker:
            add(
                issues,
                "BŁĄD",
                "COM003",
                "początkowe pominięcie materiału komentarza nie zostało oznaczone […]",
            )
        cursor = position + len(segment)
        kept_segments += 1

    if kept_segments and selected_source[cursor:].strip() and not ends_with_marker:
        add(
            issues,
            "BŁĄD",
            "COM003",
            "końcowe pominięcie materiału komentarza nie zostało oznaczone […]",
        )
    if not OMISSION_RE.search(body) and body.strip("\n") != selected_source.strip("\n"):
        add(
            issues,
            "OSTRZEŻENIE",
            "COM101",
            "wyciąg nie zawiera znacznika pominięcia; sprawdź, czy jest kompletną sekcją",
        )


def section_ranges(markdown: str) -> tuple[list[str], dict[str, tuple[int, int]]]:
    headings = [
        (match.start(), match.group(1), match.group(2))
        for match in MARKDOWN_HEADING_RE.finditer(markdown)
    ]
    h2 = [(offset, title) for offset, marks, title in headings if marks == "##"]
    ranges: dict[str, tuple[int, int]] = {}
    for index, (offset, title) in enumerate(h2):
        start = markdown.find("\n", offset)
        start = len(markdown) if start < 0 else start + 1
        end = h2[index + 1][0] if index + 1 < len(h2) else len(markdown)
        ranges[title] = (start, end)
    return [title for _, title in h2], ranges


def labeled_field(markdown: str, label: str) -> list[tuple[int, int, str, str]]:
    pattern = re.compile(
        rf"(?ms)^\*\*{re.escape(label)}:\*\*[ \t]*(\S.*?)"
        r"(?=\n[ \t]*\n|\n##|\Z)"
    )
    return [
        (
            match.start(),
            match.end(),
            re.sub(r"\s+", " ", match.group(1)).strip(),
            match.group(1).strip(),
        )
        for match in pattern.finditer(markdown)
    ]


def check_biblical_quotes(
    markdown: str,
    references: list[tuple[int, int, str, re.Match[str], list[tuple[int, int, str]]]],
    passage_verses: list[tuple[int, int, str]],
    issues: list[Issue],
) -> None:
    passage_texts = [text for _, _, text in passage_verses]
    for quote_match in QUOTE_RE.finditer(markdown):
        quote = quote_match.group(1)
        direct: tuple[int, int, str, re.Match[str], list[tuple[int, int, str]]] | None = None
        for record in references:
            start, end, _, _, _ = record
            if start >= quote_match.end():
                between = markdown[quote_match.end() : start]
                if len(between) <= 40 and re.fullmatch(
                    r"\s*(?:[,;:—-]\s*)?"
                    r"(?:(?:jak\s+)?(?:mówi|podaje|stwierdza|czytamy(?:\s+w)?)\s+)?"
                    r"(?:[\(\[]\s*)?(?:por\.\s*)?",
                    between,
                    flags=re.I,
                ):
                    direct = record
                    break
            elif end <= quote_match.start():
                between = markdown[end : quote_match.start()]
                if len(between) <= 80 and re.fullmatch(
                    r"\s*[)\]]?\s*(?:(?:w\s+wersecie\s+\d+\s+)?"
                    r"(?:czytamy|tekst\s+mówi|werset\s+brzmi|brzmi|mówi))?\s*:?\s*",
                    between,
                    flags=re.I,
                ):
                    direct = record

        if direct is not None:
            verses = direct[4]
            if verses and quote not in " ".join(text for _, _, text in verses):
                add(
                    issues,
                    "BŁĄD",
                    "BIB002",
                    f"cytat „{quote}” nie jest znakowo zgodny ze wskazanym tekstem Bible.json",
                )
            continue

        if quote in " ".join(passage_texts):
            continue
        if WORD_RE.search(quote):
            add(
                issues,
                "OSTRZEŻENIE",
                "DOC102",
                f"frazy „{quote}” nie znaleziono znakowo w opracowywanym fragmencie "
                "ani nie powiązano jej bezpośrednio z odnośnikiem; sprawdź, czy jest "
                "cytatem biblijnym, a jeśli nie — oznacz ją inaczej",
            )


def check_outline(
    root: Path,
    fragment_dir: Path,
    passage: object,
    issues: list[Issue],
    final: bool,
    allow_long: bool,
    document_path: Path | None = None,
) -> None:
    path = document_path or fragment_dir / "5w5.md"
    if not path.is_file():
        add(issues, "BŁĄD", "DOC001", f"brak pliku {path}")
        return
    markdown = path.read_text(encoding="utf-8").replace("\r\n", "\n")

    expected_title = f"# {prose_reference(passage)} — 5w5"
    h1 = [
        title
        for _, marks, title in (
            (m.start(), m.group(1), m.group(2))
            for m in MARKDOWN_HEADING_RE.finditer(markdown)
        )
        if marks == "#"
    ]
    if h1 != [expected_title.removeprefix("# ")]:
        add(
            issues,
            "BŁĄD",
            "REF002",
            f"tytuł 5w5.md powinien brzmieć dokładnie: {expected_title}",
        )
    elif not markdown.startswith(expected_title + "\n"):
        add(issues, "BŁĄD", "DOC001", "przed tytułem 5w5.md znajduje się dodatkowy tekst")

    sections, ranges = section_ranges(markdown)
    if sections != EXPECTED_SECTIONS:
        add(
            issues,
            "BŁĄD",
            "DOC001",
            "5w5.md musi mieć dokładnie pięć wymaganych nagłówków H2 "
            "we właściwej kolejności",
        )
    else:
        for title in EXPECTED_SECTIONS:
            start, end = ranges[title]
            if not markdown[start:end].strip():
                add(issues, "BŁĄD", "DOC001", f"sekcja '{title}' jest pusta")

    heading_matches = list(MARKDOWN_HEADING_RE.finditer(markdown))
    first_h1 = next((match for match in heading_matches if match.group(1) == "#"), None)
    first_h2 = next((match for match in heading_matches if match.group(1) == "##"), None)
    if first_h1 and first_h2:
        title_line_end = markdown.find("\n", first_h1.end())
        title_line_end = first_h1.end() if title_line_end < 0 else title_line_end + 1
        if markdown[title_line_end : first_h2.start()].strip():
            add(
                issues,
                "BŁĄD",
                "DOC001",
                "między tytułem a sekcją 1 znajduje się niedozwolony osobny wstęp",
            )

    if re.search(r"\bGFM\b", markdown):
        add(issues, "BŁĄD", "DOC002", "użyto skrótu GFM zamiast GMF")

    bible = EXTRACTOR.load_bible(root / "Bible.json")
    known_books = set(bible["books"])
    for comma_match in EXPLICIT_COMMA_REFERENCE_RE.finditer(markdown):
        if normalize_book(comma_match.group("book")) not in known_books:
            continue
        add(
            issues,
            "BŁĄD",
            "DOC003",
            f"odnośnik '{comma_match.group(0)}' używa przecinka zamiast dwukropka",
        )

    references: list[
        tuple[int, int, str, re.Match[str], list[tuple[int, int, str]]]
    ] = []
    explicit_matches = []
    for match in EXPLICIT_BIBLE_REFERENCE_RE.finditer(markdown):
        book = normalize_book(match.group("book"))
        if book not in known_books and book.casefold() in NON_BOOK_REFERENCE_LEADS:
            continue
        explicit_matches.append(match)
    explicit_spans = [(match.start(), match.end()) for match in explicit_matches]
    reference_events: list[tuple[int, bool, re.Match[str]]] = [
        (match.start(), True, match) for match in explicit_matches
    ]
    reference_events.extend(
        (match.start(), False, match)
        for match in IMPLICIT_BIBLE_REFERENCE_RE.finditer(markdown)
        if not any(start <= match.start() < end for start, end in explicit_spans)
    )

    previous_end: int | None = None
    previous_book: str | None = None
    for _, is_explicit, match in sorted(reference_events, key=lambda item: item[0]):
        if is_explicit:
            book = normalize_book(match.group("book"))
            if book not in known_books:
                suggestions = difflib.get_close_matches(
                    book, sorted(known_books), n=1, cutoff=0.65
                )
                suggestion = (
                    f"; czy chodziło o '{suggestions[0]}'?" if suggestions else ""
                )
                add(
                    issues,
                    "BŁĄD",
                    "DOC004",
                    f"nieznany skrót księgi '{match.group('book')}' w odnośniku"
                    f"{suggestion}",
                )
                continue
        else:
            bridge = (
                markdown[previous_end : match.start()]
                if previous_end is not None
                else ""
            )
            inherits_book = bool(
                previous_book
                and re.fullmatch(r"\s*[;,]\s*(?:por\.\s*)?", bridge, flags=re.I)
            )
            book = previous_book if inherits_book else passage.book

        verses = collect_reference(bible, book, match, issues)
        compact_verses, reference_end = collect_compact_references(
            bible, book, match, markdown, issues
        )
        verses.extend(compact_verses)
        check_reference_tail(markdown, match, issues, reference_end)
        references.append((match.start(), reference_end, book, match, verses))
        previous_end = reference_end
        previous_book = book

    _, passage_verses, _ = EXTRACTOR.validate_and_collect(bible, passage)
    check_biblical_quotes(
        markdown,
        sorted(references, key=lambda record: record[0]),
        passage_verses,
        issues,
    )

    section_three = ranges.get("3. GMF + ORPS")
    for label in ("GMF", "ORPS"):
        fields = labeled_field(markdown, label)
        if len(fields) != 1:
            add(
                issues,
                "BŁĄD",
                "DOC002",
                f"pole {label} musi wystąpić dokładnie raz",
            )
            continue
        position, _, value, raw_value = fields[0]
        if section_three and not (section_three[0] <= position < section_three[1]):
            add(issues, "BŁĄD", "DOC002", f"pole {label} musi być w sekcji 3")
        if sentence_count(value) != 1:
            add(
                issues,
                "BŁĄD",
                "DOC002",
                f"pole {label} musi być jednym pełnym zdaniem",
            )
        if not re.search(r"[.!?](?:[”’\"')\]]*)$", raw_value):
            add(
                issues,
                "BŁĄD",
                "DOC002",
                f"pole {label} musi kończyć się znakiem końca zdania",
            )
        if re.search(r"(?m)^\s*[-+*]\s+", raw_value):
            add(
                issues,
                "BŁĄD",
                "DOC002",
                f"pole {label} nie może zawierać listy ani dopisku punktowego",
            )
        limit = 70 if label == "GMF" else 55
        words = len(WORD_RE.findall(value))
        if words > limit:
            add(
                issues,
                "OSTRZEŻENIE",
                "DOC104",
                f"pole {label} ma {words} słów; sprawdź jego zwięzłość",
            )

    if section_three:
        start, end = section_three
        field_spans = sorted(
            (field_start, field_end)
            for label in ("GMF", "ORPS")
            for field_start, field_end, _, _ in labeled_field(markdown, label)
            if start <= field_start < end
        )
        residue = markdown[start:end]
        for field_start, field_end in reversed(field_spans):
            relative_start = field_start - start
            relative_end = field_end - start
            residue = residue[:relative_start] + residue[relative_end:]
        if residue.strip():
            add(
                issues,
                "BŁĄD",
                "DOC002",
                "sekcja 3 może zawierać wyłącznie po jednym polu GMF i ORPS",
            )

    if not final:
        return

    words = count_words(markdown)
    if words > 900 and not allow_long:
        add(
            issues,
            "BŁĄD",
            "DOC005",
            f"5w5.md ma {words} słów bez nagłówków; maksimum bez wyjątku to 900",
        )
    elif words < 650 or words > 850:
        add(
            issues,
            "OSTRZEŻENIE",
            "DOC101",
            f"5w5.md ma {words} słów bez nagłówków; cel to 650–850",
        )

    for number, paragraph in enumerate(re.split(r"\n\s*\n", markdown), 1):
        if paragraph.lstrip().startswith("#"):
            continue
        paragraph_words = len(WORD_RE.findall(paragraph))
        if paragraph_words > 180:
            add(
                issues,
                "OSTRZEŻENIE",
                "DOC104",
                f"akapit {number} ma {paragraph_words} słów; sprawdź czytelność",
            )
    if len(re.findall(r"\?", markdown)) >= 3:
        add(
            issues,
            "OSTRZEŻENIE",
            "DOC103",
            "tekst zawiera co najmniej trzy pytania; sprawdź, czy nie przyjmuje tonu kazania",
        )


def check_pdf(fragment_dir: Path, issues: list[Issue]) -> None:
    path = fragment_dir / "5w5.pdf"
    if not path.is_file():
        add(issues, "BŁĄD", "PDF001", "brak pliku 5w5.pdf")
        return
    with path.open("rb") as handle:
        if handle.read(5) != b"%PDF-":
            add(issues, "BŁĄD", "PDF002", "plik 5w5.pdf nie ma nagłówka PDF")


def validate_fragment(
    root: Path,
    fragment_dir: Path,
    phase: str = "final",
    allow_long: bool = False,
    commentary_alias: str | None = None,
    document_path: Path | None = None,
    commentary_path: Path | None = None,
) -> list[Issue]:
    issues: list[Issue] = []
    allowed_files = {"Bible.md", "Commentary.md", "5w5.md", "5w5.pdf"}
    unexpected = sorted(
        item.name
        for item in fragment_dir.iterdir()
        if not item.name.startswith(".") and item.name not in allowed_files
    )
    if unexpected:
        add(
            issues,
            "BŁĄD",
            "REF001",
            "katalog fragmentu zawiera dodatkowe elementy: " + ", ".join(unexpected),
        )
    if fragment_dir.resolve().parent.parent != root.resolve() / STUDY_ROOT:
        add(
            issues,
            "BŁĄD",
            "REF001",
            f"katalog opracowania 5w5 powinien leżeć w {STUDY_ROOT}/<SKRÓT>/",
        )
    passage, verses, ordinals = canonical_passage(root, fragment_dir, issues)
    if passage is None:
        return issues

    check_bible(fragment_dir, passage, verses, issues)
    check_commentary(
        fragment_dir, passage, ordinals, issues, commentary_path, commentary_alias
    )
    if phase != "sources":
        check_outline(
            root,
            fragment_dir,
            passage,
            issues,
            final=phase == "final",
            allow_long=allow_long,
            document_path=document_path,
        )

    add(
        issues,
        "RECENZJA",
        "SEM001",
        "porównaj wyciąg z podanym źródłem i oceń wystarczalność materiału",
    )
    if phase != "sources":
        add(
            issues,
            "RECENZJA",
            "SEM002",
            "sprawdź strukturę, GMF i jego rozpoznawalność bez odnośnika, ORPS, "
            "kotwice tez i granice pewności",
        )
    if phase == "final":
        check_pdf(fragment_dir, issues)
        add(
            issues,
            "RECENZJA",
            "SEM003",
            "sprawdź teologię biblijną, przejście do zastosowania i naturalność polszczyzny",
        )
    return issues


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sprawdź mechaniczne kryteria katalogu opracowania 5w5."
    )
    parser.add_argument("fragment", type=Path, help="Np. '5w5/2Tm/2Tm 2,20-26'.")
    parser.add_argument(
        "--phase",
        choices=("sources", "outline", "final"),
        default="final",
        help="Zakres bramki: źródła, szkielet albo gotowe opracowanie.",
    )
    parser.add_argument(
        "--allow-long",
        action="store_true",
        help="Zmień przekroczenie 900 słów w ostrzeżenie (tylko na polecenie użytkownika).",
    )
    parser.add_argument(
        "--commentary",
        type=Path,
        help="Eksport źródłowy w Markdown do znakowego porównania wyciągu.",
    )
    parser.add_argument(
        "--commentary-alias",
        help="Dodatkowa nazwa księgi w nagłówkach eksportu podanego przez --commentary.",
    )
    parser.add_argument(
        "--document",
        type=Path,
        help=(
            "W fazie outline sprawdź wskazany roboczy dokument zamiast "
            "docelowego 5w5.md."
        ),
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=PROJECT_ROOT,
        help=argparse.SUPPRESS,
    )
    args = parser.parse_args()
    if args.commentary_alias and args.commentary is None:
        parser.error("--commentary-alias wymaga opcji --commentary.")
    return args


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    fragment = args.fragment
    if not fragment.is_absolute():
        fragment = root / fragment
    if not fragment.is_dir():
        print(f"Błąd użycia: nie znaleziono katalogu {fragment}", file=sys.stderr)
        return 2

    if args.document is not None and args.phase != "outline":
        print(
            "Błąd użycia: opcja --document jest dostępna wyłącznie z --phase outline",
            file=sys.stderr,
        )
        return 2
    document = args.document
    if document is not None:
        document = document.resolve()
        if not document.is_file():
            print(f"Błąd użycia: nie znaleziono dokumentu {document}", file=sys.stderr)
            return 2

    try:
        issues = validate_fragment(
            root,
            fragment,
            phase=args.phase,
            allow_long=args.allow_long,
            commentary_alias=args.commentary_alias,
            document_path=document,
            commentary_path=args.commentary,
        )
    except (OSError, RuntimeError) as exc:
        print(f"Błąd użycia: {exc}", file=sys.stderr)
        return 2

    final_document = fragment / "5w5.md"
    if args.phase == "final" and final_document.is_file():
        print(
            f"Długość: {count_words(final_document.read_text(encoding='utf-8'))} "
            "słów bez nagłówków."
        )
    labels = {"BŁĄD": "BŁĄD", "OSTRZEŻENIE": "OSTRZEŻENIE", "RECENZJA": "RECENZJA"}
    for issue in issues:
        print(f"[{labels[issue.level]} {issue.code}] {issue.message}")
    errors = sum(issue.level == "BŁĄD" for issue in issues)
    warnings = sum(issue.level == "OSTRZEŻENIE" for issue in issues)
    reviews = sum(issue.level == "RECENZJA" for issue in issues)
    print(
        f"Wynik automatyczny: {errors} błędów, {warnings} ostrzeżeń; "
        f"do recenzji semantycznej: {reviews}."
    )
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
