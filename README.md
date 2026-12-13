<p align="center">
  <img src="assets/logo.svg?ID=1" alt="Logo KEKS" width="160">
</p>

# KEKS

**Kazania ekspozycyjne i pięciominutowe opracowania fragmentów i całych ksiąg Biblii (5w5) po polsku.**

## Cel

KEKS pomaga przygotować krótkie studium biblijne 5w5 i kazanie ekspozycyjne. Obie formy korzystają z tekstu EIB z [`Bible.json`](Bible.json) i z kilku komentarzy z biblioteki Logos.

- **5w5** to konspekt DOCX z sześcioma wierszami: kontekst, struktura, główne przesłanie, oczekiwana reakcja pierwszych odbiorców, teologia biblijna i zastosowanie. [Przykład: Łk 1:67–80 (Benedictus)](5w5/%C5%81k/%C5%81k%201,67-80/%C5%81k%201,67-80%20-%205w5.docx). 5w5 całej księgi ogląda ją z lotu ptaka i dzieli na kilka dużych bloków.
- **Kazanie** powstaje z dopracowanego 5w5 tej samej perykopy i prowadzi słuchacza od czytania przez objaśnienie tekstu do odpowiedzi. Też jest dokumentem DOCX.

Zasady pracy agentów opisuje [`AGENTS.md`](AGENTS.md), wymagania wobec treści [standard 5w5](tools/styl_5w5.md) i [standard KEKS](tools/keks_zasady.md), a kolejność pracy skille w [`.agents/skills`](.agents/skills).

## Pliki

```text
5w5/2Tm/2Tm 4,1-8/
├── Bible.md                  tekst EIB z Bible.json
├── Commentary.md             wyciągi z komentarzy z metryką
└── 2Tm 4,1-8 - 5w5.docx      konspekt 5w5
5w5/2Tm/2Tm/                  5w5 całej księgi: katalog i odnośnik to sam skrót
kazania/Dz/Dz 20,17-38/
├── szkielet.md               plan kazania z rejestrem tez
└── Dz 20,17-38 - Kazanie.docx
```

Wzory dokumentów leżą w [`tools/5w5.docx`](tools/5w5.docx) i [`tools/kazanie.docx`](tools/kazanie.docx). Wzorem toku i głosu kazania ewangelizacyjnego i kazania przy chrzcie są kazania autora w [`tools/przyklady_kazan`](tools/przyklady_kazan).

## Jak zamówić

```text
Przygotuj 5w5 dla 2Tm 2,20-26.
Przygotuj 5w5 całej księgi 2Tm.
Użyj $write-sermon i przygotuj kazanie ekspozycyjne do Jo 3:1–10.
```

Skill `$write-5w5` prowadzi od źródeł przez szkielet do konspektu DOCX. Skill `$write-sermon` zaczyna od dopracowanego 5w5, a gdy go brak, najpierw je przygotowuje i czeka na akceptację. Sam `$extract-5w5-sources` przygotowuje wyłącznie `Bible.md` i `Commentary.md`.

## Narzędzia

Podgląd odnośnika i wydobycie `Bible.md`:

```text
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26" --dry-run
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26"
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm" --dry-run
```

Bramki 5w5: źródła, roboczy szkielet w Markdown i gotowy konspekt DOCX. Ostatnie polecenie zapisuje treść konspektu jako szkielet Markdown, np. do korekty albo do kazania.

```text
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase sources
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase outline --document "/tmp/…/szkielet.md"
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26"
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --export-outline "/tmp/…/konspekt.md"
```

Bramki kazania: podstawa w katalogu 5w5, `szkielet.md` i DOCX kazania z czytaniem, cytatami i orientacyjnym czasem. Ostatnie polecenie zapisuje tekst kazania do recenzji.

```text
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase sources
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase outline
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10"
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --export-text "/tmp/…/kazanie.md"
```

Walidatory rozróżniają `BŁĄD` (kod wyjścia 1), `OSTRZEŻENIE` (do usunięcia albo uzasadnienia) i `RECENZJA` (kwestia, którą ocenia recenzja). Sens, wierność źródłom i siłę prozy ocenia recenzja według standardu.

## Testy

Skrypty korzystają wyłącznie ze standardowej biblioteki Pythona.

```text
python3 -m unittest discover -s tests -v
```

Testy obejmują parser zakresów i całych ksiąg, wybór sekcji komentarza, dokładność źródeł, czytnik DOCX oraz mutacje reguł szkieletu, konspektu i kazania. Źródła fragmentu `5w5/2Tm/2Tm 2,20-26` i oba wzory z `tools/` są próbkami regresyjnymi.
