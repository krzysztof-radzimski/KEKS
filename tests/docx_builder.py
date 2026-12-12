"""Buduje minimalne pliki DOCX dla testów bramek jakości.

Pliki powstają wyłącznie w katalogach tymczasowych testów i zawierają tylko
części potrzebne czytnikowi z tools/qa_5w5.py.
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from xml.sax.saxutils import escape


STUDY_LABELS = (
    "KONTEKST",
    "STRUKTURA",
    "GŁÓWNE PRZESŁANIE",
    "OCZEKIWANA REAKCJA ODBIORCÓW",
    "TEOLOGIA BIBLIJNA",
    "ZASTOSOWANIE",
)
LIST_ROWS = {"KONTEKST", "STRUKTURA", "TEOLOGIA BIBLIJNA", "ZASTOSOWANIE"}

_NAMESPACE = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" '
    'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/'
    'vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" ContentType="application/'
    'vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
    "</Types>"
)
_PACKAGE_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
    '2006/relationships/officeDocument" Target="word/document.xml"/>'
    "</Relationships>"
)
_DOCUMENT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
    '2006/relationships/styles" Target="styles.xml"/>'
    "</Relationships>"
)
_STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f"<w:styles {_NAMESPACE}>"
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Tytuł"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Podtytuł"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/>'
    '<w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="list paragraph"/></w:style>'
    "</w:styles>"
)


def paragraph(
    text: str, style: str | None = None, *, listed: bool = False, bold: bool = False
) -> str:
    properties = ""
    if style:
        properties += f'<w:pStyle w:val="{style}"/>'
    if listed:
        properties += '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
    run_properties = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return (
        f"<w:p>{f'<w:pPr>{properties}</w:pPr>' if properties else ''}"
        f'<w:r>{run_properties}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
    )


def table(rows: list[tuple[str, list[str]]]) -> str:
    cells = []
    for label, items in rows:
        content = "".join(
            paragraph(item, "ListParagraph" if label in LIST_ROWS else None, listed=label in LIST_ROWS)
            for item in items
        ) or paragraph("")
        cells.append(f"<w:tr><w:tc>{paragraph(label, bold=True)}</w:tc><w:tc>{content}</w:tc></w:tr>")
    return f"<w:tbl>{''.join(cells)}</w:tbl>"


def write_docx(path: Path, blocks: list[str]) -> Path:
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f"<w:document {_NAMESPACE}><w:body>{''.join(blocks)}"
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>'
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", _CONTENT_TYPES)
        archive.writestr("_rels/.rels", _PACKAGE_RELS)
        archive.writestr("word/_rels/document.xml.rels", _DOCUMENT_RELS)
        archive.writestr("word/document.xml", document)
        archive.writestr("word/styles.xml", _STYLES)
    return path


def write_study(path: Path, title: str, rows: dict[str, list[str]]) -> Path:
    """Konspekt 5w5: tytuł nad tabelą i wiersze w kolejności podanego słownika."""
    return write_docx(
        path, [paragraph(title), table(list(rows.items())), paragraph("")]
    )


def write_sermon(path: Path, paragraphs: list[tuple[str, str | None]]) -> Path:
    """Kazanie: kolejne akapity jako pary (tekst, identyfikator stylu)."""
    blocks = []
    for text, style in paragraphs:
        number, _, rest = text.partition(" ")
        if style == "Quote" and number.isdigit():
            blocks.append(
                f'<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr>'
                f"<w:r><w:rPr><w:b/></w:rPr><w:t>{number}</w:t></w:r>"
                f'<w:r><w:t xml:space="preserve"> {escape(rest)}</w:t></w:r></w:p>'
            )
        else:
            blocks.append(paragraph(text, style))
    return write_docx(path, blocks)
