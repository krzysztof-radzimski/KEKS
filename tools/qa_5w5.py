#!/usr/bin/env python3
"""Deterministyczna bramka jakości dla katalogu opracowania 5w5 fragmentu albo całej księgi.

Skrypt sprawdza wyłącznie własności mechaniczne źródeł, roboczego szkieletu
w Markdown i konspektu DOCX. Poprawność egzegezy, adekwatność wyciągu
komentarza i jakość zastosowania wymagają osobnej recenzji.
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from xml.etree import ElementTree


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
# Etykiety wierszy konspektu DOCX w obowiązkowej kolejności (wzór: tools/5w5.docx).
STUDY_LABELS = (
    "KONTEKST",
    "STRUKTURA",
    "GŁÓWNE PRZESŁANIE",
    "OCZEKIWANA REAKCJA ODBIORCÓW",
    "TEOLOGIA BIBLIJNA",
    "ZASTOSOWANIE",
)
STUDY_SUFFIX = " - 5w5.docx"
STUDY_TITLE_PREFIX = "Konspekt studium biblijnego – "
WORDS_PER_MINUTE = 145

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
MARKDOWN_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.MULTILINE)
OMISSION_RE = re.compile(r"(?m)^\s*\[…\]\s*$")
# Nowe metryki i punkty mają półpauzę. W starszych plikach separatorem była pauza.
SOURCE_LINE_RE = re.compile(r"> Źródło [–—] (?P<details>\s*\S.*)")
PRIORITY_RE = re.compile(r"> Priority – (?P<count>\d+)(?: – (?P<reason>.+))?")
SOURCE_NAME_RE = re.compile(r"(?P<name>[^*\n]+?,\s*\*[^*\n]+\*)")
WORD_RE = re.compile(r"[0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+(?:[–-][0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+)*")
ABBREVIATION_RE = re.compile(
    r"\b(?:np|por|tj|tzn|m\.in|św|dr|ks|itd|itp|zob)\.", flags=re.I
)
SENTENCE_END_RE = re.compile(r"[.!?][”’\"')\]]*$")
# Znacznik niewypełnionego miejsca we wzorach tools/5w5.docx i tools/kazanie.docx.
TEMPLATE_MARK_RE = re.compile(r"\[\[|\]\]")
# Fragment w `…`, np. kotwica z nagłówkiem komentarza „(2 Tim 2:14–26)”, nie jest odnośnikiem EIB.
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")
# Punkty Struktury w perykopie oraz w całej księdze.
STRUCTURE_ITEM_RE = re.compile(
    r"(?P<lead>ww?\.\s*\d+(?::\d+)?(?:\s*[–—-]\s*\d+(?::\d+)?)?)\s+[–—]\s+(?P<body>\S.*)",
    re.S,
)
# Punkt Struktury 5w5 całej księgi: „1:1–2:13 – jedno zdanie”.
BOOK_STRUCTURE_ITEM_RE = re.compile(
    r"(?P<lead>\d+:\d+(?:\s*[–—-]\s*(?:\d+:)?\d+)?)\s+[–—]\s+(?P<body>\S.*)", re.S
)
# Zakres z prowadzenia punktu Struktury w obu postaciach; brak rozdziału = rozdział bieżący.
STRUCTURE_RANGE_RE = re.compile(
    r"(?:ww?\.\s*)?(?:(?P<sc>\d+):)?(?P<sv>\d+)"
    r"(?:\s*[–—-]\s*(?:(?P<ec>\d+):)?(?P<ev>\d+))?"
)
# Punkt Teologii biblijnej z odnośnikiem i objaśnieniem.
THEOLOGY_ITEM_RE = re.compile(
    rf"(?P<lead>{EXPLICIT_BIBLE_REFERENCE_RE.pattern})(?:\s+[–\u2014](?:\s+(?P<body>\S.*))?)?", re.S
)
PLACEHOLDER_RE = re.compile(
    r"(?:TODO|TBD|do (?:uzupełnienia|wpisania)|tu (?:miał|miała|miało) być\b.*|<[^<>]+>|\[\[.+?\]\])[.!…]*",
    re.I,
)

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HEADING_STYLE_RE = re.compile(
    r"^(?:(?:heading|nagłówek)\s*\d+|title|tytuł|subtitle|podtytuł)$", re.IGNORECASE
)
NON_BREAKING_SPACES = str.maketrans({" ": " ", " ": " ", " ": " "})


@dataclass(frozen=True)
class Issue:
    level: str
    code: str
    message: str


@dataclass(frozen=True)
class DocxParagraph:
    text: str
    heading: bool
    listed: bool


@dataclass(frozen=True)
class DocxTable:
    rows: tuple[tuple[tuple[DocxParagraph, ...], ...], ...]


@dataclass(frozen=True)
class StudyDocx:
    title: str
    rows: tuple[tuple[str, tuple[DocxParagraph, ...]], ...]

    def row(self, label: str) -> tuple[DocxParagraph, ...]:
        return dict(self.rows).get(label, ())


class DocxError(Exception):
    """Plik nie jest czytelnym dokumentem DOCX."""


def load_extractor(path: Path = EXTRACTOR_PATH) -> ModuleType:
    spec = importlib.util.spec_from_file_location("_extract_5w5_sources", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Nie można załadować ekstraktora: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


EXTRACTOR = load_extractor()
# Opracowania 5w5 leżą w <korzeń>/5w5/<SKRÓT>/<SKRÓT rozdział,zakres>/,
# a 5w5 całej księgi w <korzeń>/5w5/<SKRÓT>/<SKRÓT>/.
STUDY_ROOT = EXTRACTOR.DEFAULT_OUTPUT_ROOT


def add(issues: list[Issue], level: str, code: str, message: str) -> None:
    issues.append(Issue(level, code, message))


def prose_reference(passage: object) -> str:
    return passage.folder_reference.replace(",", ":").replace("-", "–")


def study_title_reference(passage: object, bible: dict) -> str:
    """Odnośnik w tytule konspektu; cała księga ma pełną nazwę z pola bname."""
    if passage.whole_book:
        return bible["books"][passage.book].get("bname") or passage.book
    return prose_reference(passage)


def verse_label(book: str, first: tuple[int, int], last: tuple[int, int]) -> str:
    """Zakres wersetów w zapisie konspektu, np. „2Tm 1:3–18” albo „2Tm 1:3–2:13”."""
    start = f"{book} {first[0]}:{first[1]}"
    if first == last:
        return start
    if first[0] == last[0]:
        return f"{start}–{last[1]}"
    return f"{start}–{last[0]}:{last[1]}"


def one_line(text: str) -> str:
    return re.sub(r"\s+", " ", text.translate(NON_BREAKING_SPACES)).strip()


def spacing_note(quote: str, source: str) -> str:
    """Wyjaśnia różnicę w odstępach bez zmiany wyniku porównania znakowego."""
    normalized = one_line(quote)
    if normalized and normalized in one_line(source):
        return " Różnica dotyczy tylko odstępów."
    return ""


def count_words(text: str) -> int:
    """Liczy słowa rozdzielone odstępami; same znaki interpunkcyjne nie są słowami."""
    return sum(1 for token in text.split() if WORD_RE.search(token))


def visible_markdown(text: str) -> str:
    """Pomija komentarze HTML bez zmiany numeracji wierszy w komunikatach."""
    return re.sub(r"<!--.*?(?:-->|\Z)", lambda m: "\n" * m.group().count("\n"), text, flags=re.S)


def has_content(text: str, *, excerpt: bool = False) -> bool:
    """Odrzuca puste pola i jawne znaczniki robocze. Sens ocenia recenzja."""
    visible = visible_markdown(text)
    if not excerpt and TEMPLATE_MARK_RE.search(visible):
        return False
    for line in visible.splitlines():
        value = re.sub(r"^(?:[-+*>]|\d+[.)])\s+", "", line.strip())
        if re.search(r"[^\W\d_]", value) and not PLACEHOLDER_RE.fullmatch(value):
            return True
    return False


def sentence_count(text: str) -> int:
    """Ostrożna heurystyka dla krótkich wypowiedzi w konspekcie."""
    protected = ABBREVIATION_RE.sub("", text)
    # Kropka w cytacie i kropka po jego odnośniku kończą to samo zdanie.
    protected = re.sub(rf"(?<=”)\s+\((?:{BOOK_TOKEN_RE}\s+)?\d+:\d+[^()]*\)", "", protected)
    # Pytanie przytoczone wewnątrz zdania może kończyć się przed małą literą.
    # Kolejne zdanie może zaczynać się od księgi z numerem, np. 1Tm 3:15.
    endings = re.findall(
        r"[.!?](?![”’\"]\s+[a-ząćęłńóśźż])"
        rf"(?=[”’\"')\]]*(?:\s+[„«\"(]?(?:[^\W\d_]|{BOOK_TOKEN_RE}\s+\d+:)|\s*$))",
        protected,
    )
    return len(endings)


def normalize_book(book: str) -> str:
    return book.replace(" ", "")


# ---------------------------------------------------------------- DOCX


def _switched_on(properties: ElementTree.Element | None, tag: str) -> bool:
    if properties is None:
        return False
    node = properties.find(f"{W_NS}{tag}")
    return node is not None and node.get(f"{W_NS}val", "1").lower() not in {
        "0",
        "false",
        "off",
    }


def _children(parent: ElementTree.Element, tag: str):
    """Bezpośrednie elementy o danym znaczniku, także wewnątrz kontrolek treści."""
    for child in parent:
        if child.tag == f"{W_NS}{tag}":
            yield child
        elif child.tag == f"{W_NS}sdt":
            content = child.find(f"{W_NS}sdtContent")
            if content is not None:
                yield from _children(content, tag)


def read_styles(archive: zipfile.ZipFile) -> dict[str, tuple[bool, bool]]:
    """Mapuje identyfikator stylu akapitu na (nagłówek, lista)."""
    try:
        root = ElementTree.fromstring(archive.read("word/styles.xml"))
    except KeyError:
        return {}
    styles: dict[str, tuple[bool, bool]] = {}
    for style in root.findall(f"{W_NS}style"):
        if style.get(f"{W_NS}type") != "paragraph":
            continue
        style_id = style.get(f"{W_NS}styleId", "")
        name_node = style.find(f"{W_NS}name")
        name = name_node.get(f"{W_NS}val", "") if name_node is not None else ""
        properties = style.find(f"{W_NS}pPr")
        outline = properties is not None and any(
            level.get(f"{W_NS}val", "9") != "9"
            for level in properties.findall(f"{W_NS}outlineLvl")
        )
        listed = properties is not None and properties.find(f"{W_NS}numPr") is not None
        heading = outline or any(
            HEADING_STYLE_RE.match(candidate.strip()) for candidate in (name, style_id)
        )
        styles[style_id] = (heading, listed)
    return styles


def _paragraph(element: ElementTree.Element, styles: dict[str, tuple[bool, bool]]) -> DocxParagraph:
    parts: list[str] = []
    bold_runs: list[bool] = []
    for run in element.iter(f"{W_NS}r"):
        run_text: list[str] = []
        for node in run:
            if node.tag == f"{W_NS}t":
                run_text.append(node.text or "")
            elif node.tag == f"{W_NS}tab":
                run_text.append("\t")
            elif node.tag in (f"{W_NS}br", f"{W_NS}cr"):
                run_text.append("\n")
            elif node.tag == f"{W_NS}noBreakHyphen":
                run_text.append("-")
        text = "".join(run_text)
        parts.append(text)
        if text.strip():
            bold_runs.append(_switched_on(run.find(f"{W_NS}rPr"), "b"))
    text = "".join(parts)

    properties = element.find(f"{W_NS}pPr")
    style_id, outline, numbered = "", False, False
    if properties is not None:
        style = properties.find(f"{W_NS}pStyle")
        style_id = style.get(f"{W_NS}val", "") if style is not None else ""
        level = properties.find(f"{W_NS}outlineLvl")
        outline = level is not None and level.get(f"{W_NS}val", "9") != "9"
        numbering = properties.find(f"{W_NS}numPr")
        if numbering is not None:
            number = numbering.find(f"{W_NS}numId")
            numbered = number is None or number.get(f"{W_NS}val", "0") != "0"
    style_heading, style_listed = styles.get(
        style_id, (bool(HEADING_STYLE_RE.match(style_id)), False)
    )
    # Dokument bez stylów nagłówków: krótki, w całości pogrubiony wiersz bez kropki.
    stripped = text.strip().rstrip("”’\"')")
    bold_line = (
        bool(bold_runs)
        and all(bold_runs)
        and len(text.split()) <= 12
        and not stripped.endswith((".", "!", "?", "…", ":", ";", ","))
    )
    return DocxParagraph(
        text=text,
        heading=style_heading or outline or bold_line,
        listed=numbered or style_listed,
    )


def _blocks(parent: ElementTree.Element, styles: dict[str, tuple[bool, bool]]):
    for child in parent:
        if child.tag == f"{W_NS}p":
            yield _paragraph(child, styles)
        elif child.tag == f"{W_NS}tbl":
            rows = []
            for row in _children(child, "tr"):
                cells = []
                for cell in _children(row, "tc"):
                    cells.append(tuple(docx_paragraphs(list(_blocks(cell, styles)))))
                rows.append(tuple(cells))
            yield DocxTable(tuple(rows))
        elif child.tag == f"{W_NS}sdt":
            content = child.find(f"{W_NS}sdtContent")
            if content is not None:
                yield from _blocks(content, styles)


def read_docx(path: Path) -> list[DocxParagraph | DocxTable]:
    """Czyta akapity i tabele treści DOCX w kolejności dokumentu."""
    try:
        with zipfile.ZipFile(path) as archive:
            document = ElementTree.fromstring(archive.read("word/document.xml"))
            styles = read_styles(archive)
    except (OSError, zipfile.BadZipFile, KeyError, ElementTree.ParseError) as exc:
        raise DocxError(f"{path.name} nie jest czytelnym plikiem DOCX ({exc})") from exc
    body = document.find(f"{W_NS}body")
    if body is None:
        raise DocxError(f"{path.name} nie ma treści dokumentu")
    return list(_blocks(body, styles))


def docx_paragraphs(blocks: list[DocxParagraph | DocxTable]) -> list[DocxParagraph]:
    """Spłaszcza akapity, także z komórek tabel, w kolejności dokumentu."""
    paragraphs: list[DocxParagraph] = []
    for block in blocks:
        if isinstance(block, DocxParagraph):
            paragraphs.append(block)
        else:
            for row in block.rows:
                for cell in row:
                    paragraphs.extend(cell)
    return paragraphs


def study_docx_path(fragment_dir: Path) -> Path:
    return fragment_dir / f"{fragment_dir.name}{STUDY_SUFFIX}"


def read_study_docx(path: Path, issues: list[Issue]) -> StudyDocx | None:
    """Czyta tytuł i sześć wierszy konspektu; zgłasza błędy układu."""
    if not path.is_file():
        add(issues, "BŁĄD", "DOC001", f"brak pliku {path.name}")
        return None
    try:
        blocks = read_docx(path)
    except DocxError as exc:
        add(issues, "BŁĄD", "DOC001", str(exc))
        return None

    tables = [index for index, block in enumerate(blocks) if isinstance(block, DocxTable)]
    if len(tables) != 1:
        add(
            issues,
            "BŁĄD",
            "DOC001",
            f"{path.name} ma zawierać dokładnie jedną tabelę konspektu",
        )
        return None
    position = tables[0]
    before = [one_line(b.text) for b in blocks[:position] if one_line(b.text)]
    after = [one_line(b.text) for b in blocks[position + 1 :] if one_line(b.text)]
    title = before[0] if before else ""
    if not title:
        add(issues, "BŁĄD", "REF002", f"{path.name} nie ma tytułu nad tabelą")
    if len(before) > 1 or after:
        add(
            issues,
            "BŁĄD",
            "DOC001",
            f"{path.name} poza tytułem i tabelą zawiera dodatkowy tekst",
        )

    table = blocks[position]
    labels = tuple(
        one_line(" ".join(p.text for p in row[0])) if row else "" for row in table.rows
    )
    if labels != STUDY_LABELS or any(len(row) != 2 for row in table.rows):
        add(
            issues,
            "BŁĄD",
            "DOC001",
            "tabela konspektu musi mieć dwie kolumny i sześć wierszy z etykietami: "
            + ", ".join(STUDY_LABELS),
        )
        return None
    rows = tuple(
        (label, tuple(p for p in row[1] if one_line(p.text)))
        for label, row in zip(STUDY_LABELS, table.rows)
    )
    return StudyDocx(title=title, rows=rows)


def export_outline(study: StudyDocx, passage: object) -> str:
    """Zapisuje treść konspektu DOCX w postaci szkieletu Markdown."""

    def items(label: str) -> str:
        return "\n".join(f"- {one_line(p.text)}" for p in study.row(label))

    def field(label: str) -> str:
        return " ".join(one_line(p.text) for p in study.row(label))

    return (
        f"# {prose_reference(passage)} – 5w5\n\n"
        f"## 1. Kontekst\n\n{items('KONTEKST')}\n\n"
        f"## 2. Struktura\n\n{items('STRUKTURA')}\n\n"
        "## 3. GMF + ORPS\n\n"
        f"**GMF:** {field('GŁÓWNE PRZESŁANIE')}\n\n"
        f"**ORPS:** {field('OCZEKIWANA REAKCJA ODBIORCÓW')}\n\n"
        f"## 4. Teologia biblijna\n\n{items('TEOLOGIA BIBLIJNA')}\n\n"
        f"## 5. Zastosowanie\n\n{items('ZASTOSOWANIE')}\n"
    )


# ---------------------------------------------------------------- odnośniki i cytaty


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


def check_priority(
    sources: list[str], declaration: re.Match[str], body: str, issues: list[Issue]
) -> None:
    """Sprawdza zadeklarowaną kolejność i pokrycie. Kartę Priority sprawdza się w Logos."""
    count = int(declaration.group("count"))
    reason = declaration.group("reason") or ""
    if len(sources) < 2 or count > len(sources):
        add(issues, "BŁĄD", "COM004", "potrzeba kilku różnych komentarzy i poprawnej liczby z Priority")
    if count < 3:
        if not has_content(reason):
            add(issues, "BŁĄD", "COM004", "wyjaśnij w metryce, dlaczego w Priority było mniej niż trzy komentarze")
        else:
            add(issues, "RECENZJA", "COM004", f"potwierdź dostępność w Logos (Priority {count}) – {reason}")

    def key(name: str) -> str:
        return re.sub(r"\s*,\s*\*", ", *", one_line(name)).casefold()

    names: list[str] = []
    for source in sources:
        match = SOURCE_NAME_RE.match(source)
        if not match or not has_content(source[match.end():]) or re.search(r"<[^>]+>", source):
            add(issues, "BŁĄD", "COM002", "uzupełnij autora, *tytuł* i dane lokalizujące komentarz")
            return
        names.append(key(match.group("name")))
    if len(set(names)) != len(names):
        add(issues, "BŁĄD", "COM004", "powtórzono ten sam komentarz w metryce")

    parts = re.split(r"(?m)^##[ \t]+(.+?)$", visible_markdown(body))
    if len(parts) != 2 * len(names) + 1 or parts[0].strip():
        add(issues, "BŁĄD", "COM005", "każdemu źródłu musi odpowiadać osobny wyciąg pod nagłówkiem ##")
        return
    for index, name in enumerate(names):
        heading = SOURCE_NAME_RE.match(parts[2 * index + 1])
        content = parts[2 * index + 2]
        if not heading or key(heading.group("name")) != name:
            add(issues, "BŁĄD", "COM005", f"wyciąg {index + 1} nie odpowiada metryce lub kolejności źródeł")
        if not has_content(MARKDOWN_HEADING_RE.sub("", content), excerpt=True):
            add(issues, "BŁĄD", "COM005", f"brak tekstu komentarza w wyciągu {index + 1}")


def check_commentary(
    fragment_dir: Path,
    passage: object,
    ordinals: dict[tuple[int, int], int],
    issues: list[Issue],
    source_path: Path | None,
    commentary_alias: str | None,
    archive_review: bool = False,
) -> None:
    local_path = fragment_dir / "Commentary.md"
    if not local_path.is_file():
        add(issues, "BŁĄD", "COM001", f"brak pliku {local_path}")
        return

    title, _, remainder = local_path.read_text(encoding="utf-8").partition("\n\n")
    preamble, _, body = remainder.partition("\n\n")
    title = title.replace(" — ", " – ")
    expected_title = f"# Wyciąg z komentarza – {passage.display_reference}"
    legacy_title = f"# Wyciąg z Commentary.md – {passage.display_reference}"
    titles = {expected_title} if source_path is None else {expected_title, legacy_title}
    if title not in titles:
        add(
            issues,
            "BŁĄD",
            "REF002",
            f"tytuł Commentary.md powinien brzmieć dokładnie: {expected_title}",
        )

    preamble_lines = preamble.splitlines()
    priority = PRIORITY_RE.fullmatch(preamble_lines[-2]) if len(preamble_lines) >= 2 else None
    source_lines = preamble_lines[:-2] if priority else preamble_lines[:-1]
    sources = [SOURCE_LINE_RE.fullmatch(line) for line in source_lines]
    has_attribution = (
        len(preamble_lines) >= 2
        and preamble_lines[-1] == "> Pominięcia oznaczono `[…]`."
        and bool(sources) and all(sources)
    )
    if not has_content(MARKDOWN_HEADING_RE.sub("", body), excerpt=True):
        add(
            issues,
            "BŁĄD",
            "COM001",
            "lokalny Commentary.md nie zawiera treści źródłowej poza nagłówkami",
        )

    if priority and has_attribution:
        check_priority([m.group("details") for m in sources if m], priority, body, issues)
    if source_path is None:
        if not has_attribution:
            add(
                issues,
                "BŁĄD",
                "COM002",
                "podaj źródło wyciągu w preambule Commentary.md",
            )
        elif not priority:
            add(
                issues, "RECENZJA" if archive_review else "BŁĄD", "COM004",
                "brak deklaracji Priority w Commentary.md. Sprawdź dobór w Logos "
                "przed nową pracą. Do oceny archiwum służy --archive-review.",
            )
        if any(line.strip() == "[...]" for line in body.splitlines()):
            add(issues, "BŁĄD", "COM003", "pominięcia oznaczaj znakiem […]")
        return

    add(issues, "RECENZJA", "COM004", "porównanie pojedynczego eksportu nie potwierdza doboru źródeł z Priority")
    if passage.whole_book:
        add(
            issues,
            "BŁĄD",
            "COM001",
            "porównanie z eksportem (--commentary) obsługuje fragment, a nie całą księgę",
        )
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
    passage_text = " ".join(text for _, _, text in passage_verses)
    for quote_match in QUOTE_RE.finditer(markdown):
        quote = quote_match.group(1)
        direct: tuple[int, int, str, re.Match[str], list[tuple[int, int, str]]] | None = None
        for record in references:
            start, end, _, _, _ = record
            if start >= quote_match.end():
                between = markdown[quote_match.end() : start]
                if len(between) <= 40 and re.fullmatch(
                    r"\s*(?:[,;:–—-]\s*)?"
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
            source = " ".join(text for _, _, text in verses)
            if verses and quote not in source:
                add(
                    issues,
                    "BŁĄD",
                    "BIB002",
                    f"cytat „{quote}” nie jest znakowo zgodny ze wskazanym tekstem Bible.json."
                    + spacing_note(quote, source),
                )
            continue

        if quote in passage_text:
            continue
        if WORD_RE.search(quote):
            add(
                issues,
                "OSTRZEŻENIE",
                "DOC102",
                f"frazy „{quote}” nie znaleziono znakowo w opracowywanym fragmencie "
                "ani nie powiązano jej bezpośrednio z odnośnikiem; sprawdź, czy jest "
                "cytatem biblijnym, a jeśli nie, oznacz ją inaczej."
                + spacing_note(quote, passage_text),
            )


def check_text(text: str, passage: object, bible: dict, issues: list[Issue]) -> None:
    """Sprawdza skrót GMF, zapis i zakres odnośników oraz cytaty z Bible.json."""
    if re.search(r"\bGFM\b", text):
        add(issues, "BŁĄD", "DOC002", "użyto skrótu GFM zamiast GMF")

    known_books = set(bible["books"])
    for comma_match in EXPLICIT_COMMA_REFERENCE_RE.finditer(text):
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
    for match in EXPLICIT_BIBLE_REFERENCE_RE.finditer(text):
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
        for match in IMPLICIT_BIBLE_REFERENCE_RE.finditer(text)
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
            bridge = text[previous_end : match.start()] if previous_end is not None else ""
            inherits_book = bool(
                previous_book
                and re.fullmatch(r"\s*[;,]\s*(?:por\.\s*)?", bridge, flags=re.I)
            )
            book = previous_book if inherits_book else passage.book

        verses = collect_reference(bible, book, match, issues)
        compact_verses, reference_end = collect_compact_references(
            bible, book, match, text, issues
        )
        verses.extend(compact_verses)
        check_reference_tail(text, match, issues, reference_end)
        references.append((match.start(), reference_end, book, match, verses))
        previous_end = reference_end
        previous_book = book

    _, passage_verses, _ = EXTRACTOR.validate_and_collect(bible, passage)
    check_biblical_quotes(
        text,
        sorted(references, key=lambda record: record[0]),
        passage_verses,
        issues,
    )


def check_sentence_field(label: str, raw_value: str, issues: list[Issue]) -> None:
    """GMF i ORPS: jedno pełne zdanie bez listy."""
    value = re.sub(r"\s+", " ", raw_value).strip()
    if not has_content(value) or sentence_count(value) != 1:
        add(issues, "BŁĄD", "DOC002", f"pole {label} musi być jednym pełnym zdaniem")
    if not SENTENCE_END_RE.search(value):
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



# ---------------------------------------------------------------- szkielet Markdown


def outline_items(
    section: str, title: str, issues: list[Issue], archive_review: bool
) -> list[str]:
    """Oddziela docelowe punkty od podstawy rozstrzygnięć w notatkach."""
    items: list[str] = []
    notes = []
    for line in section.splitlines():
        if not line.strip():
            continue
        if line.startswith("- ") and not notes and has_content(line[2:]):
            items.append(line[2:])
        elif line.startswith("> ") and has_content(line[2:]):
            notes.append(line[2:])
        else:
            add(issues, "BŁĄD", "DOC001", f"{title} – oczekiwano punktu '- ' albo notatki '> ' z treścią")
    if not items:
        add(issues, "BŁĄD", "DOC001", f"{title} – brak punktów do konspektu")
    if not notes and not archive_review:
        add(issues, "BŁĄD", "DOC007", f"{title} – brak roboczego uzasadnienia pod punktami")
    return items


def check_outline(
    root: Path,
    passage: object,
    issues: list[Issue],
    document_path: Path,
    archive_review: bool = False,
) -> None:
    """Sprawdza roboczy szkielet w Markdown, podany przez --document."""
    if not document_path.is_file():
        add(issues, "BŁĄD", "DOC001", f"brak pliku {document_path}")
        return
    markdown = visible_markdown(document_path.read_text(encoding="utf-8"))

    expected_title = f"# {prose_reference(passage)} – 5w5"
    h1 = [
        match.group(2)
        for match in MARKDOWN_HEADING_RE.finditer(markdown)
        if match.group(1) == "#"
    ]
    if len(h1) != 1 or h1[0].replace(" — ", " – ") != expected_title.removeprefix("# "):
        add(
            issues,
            "BŁĄD",
            "REF002",
            f"tytuł szkieletu powinien brzmieć dokładnie: {expected_title}",
        )
    elif not markdown.startswith(f"# {h1[0]}\n"):
        add(issues, "BŁĄD", "DOC001", "przed tytułem szkieletu znajduje się dodatkowy tekst")

    bible = EXTRACTOR.load_bible(root / "Bible.json")
    sections, ranges = section_ranges(markdown)
    if sections != EXPECTED_SECTIONS:
        add(
            issues,
            "BŁĄD",
            "DOC001",
            "szkielet musi mieć dokładnie pięć wymaganych nagłówków H2 "
            "we właściwej kolejności",
        )
    else:
        items = {}
        for title in EXPECTED_SECTIONS:
            start, end = ranges[title]
            if title != "3. GMF + ORPS":
                items[title] = outline_items(markdown[start:end], title, issues, archive_review)
        check_study_items(items["2. Struktura"], items["4. Teologia biblijna"], bible, passage, issues)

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

    unquoted = CODE_SPAN_RE.sub(lambda match: " " * len(match.group()), markdown)
    check_text(unquoted, passage, bible, issues)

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
        position, _, _, raw_value = fields[0]
        if section_three and not (section_three[0] <= position < section_three[1]):
            add(issues, "BŁĄD", "DOC002", f"pole {label} musi być w sekcji 3")
        check_sentence_field(label, raw_value, issues)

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


# ---------------------------------------------------------------- konspekt DOCX


def _excerpt(text: str, size: int = 50) -> str:
    text = one_line(text)
    return text if len(text) <= size else text[: size - 1] + "…"


def check_structure_coverage(
    leads: list[str], passage: object, bible: dict, issues: list[Issue]
) -> None:
    """Części Struktury obejmują cały fragment albo całą księgę po kolei, bez luk i nakładek."""
    try:
        passage, _, ordinals = EXTRACTOR.validate_and_collect(bible, passage)
    except EXTRACTOR.ExtractionError:
        return
    verse_at = {ordinal: key for key, ordinal in ordinals.items()}
    first = ordinals[(passage.start_chapter, passage.start_verse)]
    last = ordinals[(passage.end_chapter, passage.end_verse)]

    def label(start: int, end: int) -> str:
        return verse_label(passage.book, verse_at[start], verse_at[end])

    chapter = passage.start_chapter
    covered = first - 1
    for lead in leads:
        match = STRUCTURE_RANGE_RE.fullmatch(lead)
        if match is None:
            return
        start_chapter = int(match.group("sc") or chapter)
        end_chapter = int(match.group("ec") or start_chapter)
        start_key = (start_chapter, int(match.group("sv")))
        end_key = (end_chapter, int(match.group("ev") or match.group("sv")))
        chapter = end_chapter
        start, end = ordinals.get(start_key), ordinals.get(end_key)
        if start is None or end is None or start > end or start < first or end > last:
            add(
                issues,
                "BŁĄD",
                "DOC108",
                f"zakres Struktury '{lead}' nie leży w granicach {label(first, last)}",
            )
            return
        if start <= covered:
            add(
                issues,
                "BŁĄD",
                "DOC108",
                f"zakres Struktury '{lead}' nakłada się na poprzednią część albo się cofa",
            )
        elif start > covered + 1:
            add(
                issues,
                "BŁĄD",
                "DOC108",
                f"Struktura pomija {label(covered + 1, start - 1)}",
            )
        covered = max(covered, end)
    if covered < last:
        add(issues, "BŁĄD", "DOC108", f"Struktura pomija {label(covered + 1, last)}")


def check_study_items(
    structure: list[str], theology: list[str], bible: dict, passage: object, issues: list[Issue]
) -> None:
    """Wspólna kontrola punktów szkieletu i gotowego konspektu."""
    item_re = BOOK_STRUCTURE_ITEM_RE if passage.whole_book else STRUCTURE_ITEM_RE
    shape = "1:1–2:13 – …" if passage.whole_book else "ww. 1–3 – …"
    leads: list[str] = []
    for text in structure:
        match = item_re.fullmatch(one_line(text))
        if not match or not has_content(match.group("body")):
            add(issues, "BŁĄD", "DOC106", f"brak zakresu lub myśli w „{_excerpt(text)}”. Wzór „{shape}”")
            continue
        lead = match.group("lead")
        leads.append(lead)
        body = match.group("body")
        if not SENTENCE_END_RE.search(body) or sentence_count(body) not in (1, 2):
            add(
                issues, "BŁĄD", "DOC109",
                f"Struktura ({lead}) – ujmij myśl tej części w jednym lub dwóch pełnych zdaniach",
            )
        if re.search(r"[-\u2014]|\s–|–\s", lead):
            add(issues, "BŁĄD", "DOC003", f"zakres '{lead}' powinien używać półpauzy bez spacji")
    if leads and len(leads) == len(structure):
        check_structure_coverage(leads, passage, bible, issues)
    for text in theology:
        match = THEOLOGY_ITEM_RE.fullmatch(one_line(text))
        if match and not has_content(match.group("body") or ""):
            add(issues, "BŁĄD", "DOC107", f"brak objaśnienia po odnośniku {match.group('lead')}")
        elif not match:
            add(
                issues, "RECENZJA", "DOC107",
                f"sprawdź odnośnik i objaśnienie związku w „{_excerpt(text)}”. Wzór „Rdz 22:16–17 – …”",
            )


def read_filled_study(
    path: Path,
    reference: str,
    issues: list[Issue],
    *,
    whole_book: bool = False,
    archive_review: bool = False,
) -> StudyDocx | None:
    """Sprawdza, czy plik jest wypełnionym konspektem właściwego zakresu."""
    study = read_study_docx(path, issues)
    if study is None:
        return None
    if whole_book:
        if study.title and study.title != reference:
            legacy = archive_review and study.title == STUDY_TITLE_PREFIX + reference
            add(
                issues, "RECENZJA" if legacy else "BŁĄD", "REF002",
                f"tytułem {path.name} powinna być sama nazwa księgi „{reference}”",
            )
    elif study.title and not re.fullmatch(
        rf"{re.escape(STUDY_TITLE_PREFIX + reference)}(?: \([^()\[\]]+\))?", study.title
    ):
        add(
            issues,
            "BŁĄD",
            "REF002",
            f"tytuł {path.name} powinien brzmieć: {STUDY_TITLE_PREFIX}{reference}, "
            "z utrwaloną nazwą fragmentu w nawiasie, jeśli ją ma",
        )
    if TEMPLATE_MARK_RE.search(study.title) or any(
        TEMPLATE_MARK_RE.search(p.text) for _, paragraphs in study.rows for p in paragraphs
    ):
        add(issues, "BŁĄD", "DOC001", f"{path.name} zawiera niewypełniony znacznik wzoru [[…]]")
    for label, paragraphs in study.rows:
        if not paragraphs:
            add(issues, "BŁĄD", "DOC001", f"wiersz {label} jest pusty")
        elif any(not has_content(p.text) for p in paragraphs):
            add(issues, "BŁĄD", "DOC001", f"wiersz {label} zawiera niewypełniony punkt")
    return study


def check_study_docx(
    root: Path,
    fragment_dir: Path,
    passage: object,
    issues: list[Issue],
    archive_review: bool = False,
) -> int | None:
    """Sprawdza gotowy konspekt DOCX i zwraca liczbę słów treści."""
    bible = EXTRACTOR.load_bible(root / "Bible.json")
    study = read_filled_study(
        study_docx_path(fragment_dir), study_title_reference(passage, bible), issues,
        whole_book=passage.whole_book, archive_review=archive_review,
    )
    if study is None:
        return None
    contents = [p for _, paragraphs in study.rows for p in paragraphs]

    for label, field in (("GŁÓWNE PRZESŁANIE", "GMF"), ("OCZEKIWANA REAKCJA ODBIORCÓW", "ORPS")):
        paragraphs = study.row(label)
        if len(paragraphs) > 1:
            add(issues, "BŁĄD", "DOC002", f"wiersz {label} musi być jednym akapitem")
        if any(p.listed for p in paragraphs):
            add(issues, "BŁĄD", "DOC002", f"wiersz {label} nie może być listą")
        if paragraphs:
            check_sentence_field(field, " ".join(one_line(p.text) for p in paragraphs), issues)

    check_text("\n\n".join(p.text for p in contents), passage, bible, issues)
    check_study_items(
        [p.text for p in study.row("STRUKTURA")],
        [p.text for p in study.row("TEOLOGIA BIBLIJNA")],
        bible, passage, issues,
    )
    return sum(count_words(p.text) for p in contents)


def validate_fragment(
    root: Path,
    fragment_dir: Path,
    phase: str = "final",
    allow_long: bool = False,
    commentary_alias: str | None = None,
    document_path: Path | None = None,
    commentary_path: Path | None = None,
    archive_review: bool = False,
) -> list[Issue]:
    issues: list[Issue] = []
    if commentary_path is not None and (phase != "sources" or archive_review):
        add(issues, "BŁĄD", "COM004", "pojedynczy eksport służy wyłącznie do porównania w fazie sources")
        return issues
    allowed_files = {"Bible.md", "Commentary.md", study_docx_path(fragment_dir).name}
    # Dawną kopię PDF tego samego opracowania pozostaw w spokoju.
    archive = study_docx_path(fragment_dir).with_suffix(".pdf")
    if archive.is_file() and study_docx_path(fragment_dir).is_file():
        allowed_files.add(archive.name)
    unexpected = sorted(
        item.name
        for item in fragment_dir.iterdir()
        # Ukryte pliki i blokady otwartego dokumentu Worda (~$…) nie należą do opracowania.
        if not item.name.startswith((".", "~$")) and item.name not in allowed_files
    )
    if unexpected:
        add(
            issues,
            "BŁĄD",
            "REF001",
            "katalog fragmentu zawiera dodatkowe elementy: " + ", ".join(unexpected),
        )
    comparing_export = commentary_path is not None and phase == "sources"
    if not comparing_export and fragment_dir.resolve().parent.parent != root.resolve() / STUDY_ROOT:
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
        fragment_dir, passage, ordinals, issues, commentary_path, commentary_alias, archive_review
    )
    if phase == "outline":
        if document_path is None:
            add(
                issues,
                "BŁĄD",
                "DOC001",
                "faza outline sprawdza roboczy szkielet podany przez --document",
            )
        else:
            check_outline(root, passage, issues, document_path, archive_review)
    elif phase == "final":
        check_study_docx(root, fragment_dir, passage, issues, archive_review=archive_review)

    add(
        issues,
        "RECENZJA",
        "SEM001",
        "zweryfikuj wyciągi, kolejność Priority, podstawę wniosków i wystarczalność materiału",
    )
    if phase != "sources":
        review = (
            "oceń gatunek, związek części, ton i nastrój, GMF oraz ORPS po rewizji "
            "w świetle teologii biblijnej i przekonań. W każdym wierszu sprawdź, co wnosi zdanie "
            "i gdzie ma podstawę. Odróżnij fakty z tekstu od wniosków i rekonstrukcji z Logos. "
            "Czy opis uczuć wyjaśnia intencję autora, jego argument lub reakcję odbiorców? "
            "Czy każdy punkt Struktury zwięźle oddaje myśl całego zakresu? "
            "Wskaż, gdzie zastąpiły ją opowiadanie, wyliczenie lub pytanie do słuchaczy."
        )
        if passage.whole_book:
            review = (
                "Z samych punktów Kontekstu odtwórz sytuację autora i odbiorców, powód i cel pisania. "
                "Przy liście wskaż, co wyjaśnia więź autora z adresatami i ton jego słów. "
                "Co wnosi tło historyczne? Jeśli mowa o sporze, czyją ocenę słyszymy? "
                "Wskaż brakujące związki i zdania, które tylko streszczają wywód. "
                "Przed lekturą GMF odtwórz z tekstu i Struktury cel księgi i jej główną myśl. "
                "Na podstawie wersetów odróżnij przesłanie od argumentu, który je wspiera. "
                "Czy cała GMF wynika ze Struktury i wyjaśnia rolę każdej części? "
                "Pokaż to na najtrudniejszej z nich. Czy ORPS wynika z GMF? Następnie " + review
            )
        add(issues, "RECENZJA", "SEM002", review)

        review_points = (
            "Co każdy tekst z Teologii biblijnej wyjaśnia w świetle dzieła Chrystusa? "
            "Jak zastosowania wynikają z ORPS? Kto, w jakiej sytuacji i jak może odpowiedzieć? "
            "Wskaż zbędne apele kaznodziejskie i pytania retoryczne."
        )
        if passage.whole_book:
            review_points += (
                " Czy oba wiersze oddają główne wątki księgi? "
                "Połącz w myślach podobne przykłady. Jakie odrębne odpowiedzi pozostały?"
            )
        if phase == "final":
            review_points += " Oceń język i możliwość prezentacji w pięć minut."
        add(issues, "RECENZJA", "SEM003", review_points)
    return issues


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Sprawdź mechaniczne kryteria katalogu opracowania 5w5: źródła, "
            "roboczy szkielet w Markdown albo konspekt DOCX."
        )
    )
    parser.add_argument(
        "fragment",
        type=Path,
        help="Np. '5w5/2Tm/2Tm 2,20-26' albo '5w5/2Tm/2Tm' (cała księga).",
    )
    parser.add_argument(
        "--phase",
        choices=("sources", "outline", "final"),
        help="Zakres bramki: źródła, szkielet (z --document) albo konspekt DOCX (domyślnie).",
    )
    parser.add_argument(
        "--allow-long",
        action="store_true",
        help=argparse.SUPPRESS,  # Dawna opcja pozostaje zgodna ze starszymi poleceniami.
    )
    parser.add_argument(
        "--archive-review", action="store_true",
        help="Diagnoza archiwum lub eksportu bez deklaracji Priority i notatek roboczych.",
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
        help="Roboczy szkielet w Markdown sprawdzany w fazie outline.",
    )
    parser.add_argument(
        "--export-outline",
        type=Path,
        help=(
            "Zapisz treść konspektu DOCX jako szkielet Markdown pod nową ścieżką "
            "i zakończ bez kontroli."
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
    if args.export_outline is not None and (
        args.phase or args.document or args.commentary or args.allow_long or args.archive_review
    ):
        parser.error("--export-outline nie łączy się z opcjami kontroli.")
    if args.commentary and (args.phase != "sources" or args.archive_review):
        parser.error("--commentary porównuje pojedynczy wyciąg tylko z --phase sources.")
    return args


def export_study(root: Path, fragment: Path, target: Path) -> int:
    issues: list[Issue] = []
    passage, _, _ = canonical_passage(root, fragment, issues)
    study = read_study_docx(study_docx_path(fragment), issues) if passage else None
    if passage is None or study is None:
        for issue in issues:
            print(f"[{issue.level} {issue.code}] {issue.message}")
        return 1
    target = target.resolve()
    if target.exists():
        print(f"Błąd użycia: plik {target} już istnieje", file=sys.stderr)
        return 2
    if not target.parent.is_dir():
        print(f"Błąd użycia: nie ma katalogu {target.parent}", file=sys.stderr)
        return 2
    target.write_text(export_outline(study, passage), encoding="utf-8")
    print(f"Zapisano szkielet konspektu {study_docx_path(fragment).name}: {target}")
    return 0


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    fragment = args.fragment
    if not fragment.is_absolute():
        fragment = root / fragment
    if not fragment.is_dir():
        print(f"Błąd użycia: nie znaleziono katalogu {fragment}", file=sys.stderr)
        return 2
    if args.export_outline is not None:
        try:
            return export_study(root, fragment, args.export_outline)
        except (OSError, RuntimeError) as exc:
            print(f"Błąd użycia: {exc}", file=sys.stderr)
            return 2

    phase = args.phase or "final"
    document = args.document
    if (document is not None) != (phase == "outline"):
        print(
            "Błąd użycia: faza outline wymaga --document z roboczym szkieletem, "
            "a --document działa wyłącznie z --phase outline",
            file=sys.stderr,
        )
        return 2
    if document is not None:
        document = document.resolve()
        if not document.is_file():
            print(f"Błąd użycia: nie znaleziono dokumentu {document}", file=sys.stderr)
            return 2

    try:
        issues = validate_fragment(
            root,
            fragment,
            phase=phase,
            allow_long=args.allow_long,
            commentary_alias=args.commentary_alias,
            document_path=document,
            commentary_path=args.commentary,
            archive_review=args.archive_review,
        )
    except (OSError, RuntimeError) as exc:
        print(f"Błąd użycia: {exc}", file=sys.stderr)
        return 2

    if args.archive_review:
        print("Diagnoza archiwalna. Nie potwierdza gotowości nowego opracowania.")
    if phase == "final":
        study = read_study_docx(study_docx_path(fragment), [])
        if study is not None:
            words = sum(count_words(p.text) for _, ps in study.rows for p in ps)
            minutes = f"{words / WORDS_PER_MINUTE:.1f}".replace(".", ",")
            print(f"Długość: {words} słów treści, około {minutes} min przy czytaniu całości bez pauz.")
    for issue in issues:
        print(f"[{issue.level} {issue.code}] {issue.message}")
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
