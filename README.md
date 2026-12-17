<p align="center">
  <img src="assets/logo.svg?ID=1" alt="Logo KEKS" width="160">
</p>

# KEKS

**Kazania ekspozycyjne i pięciominutowe opracowania fragmentów i całych ksiąg Biblii (5w5) po polsku.**

## Cel

KEKS pomaga przygotować krótkie studium biblijne 5w5 i kazanie ekspozycyjne. Obie formy korzystają z tekstu EIB z [`Bible.json`](Bible.json) i z kilku komentarzy z biblioteki Logos.

- **5w5 perykopy** pokazuje, jak fragment działa w swoim otoczeniu. Sześć wierszy konspektu DOCX obejmuje kontekst, strukturę, główne przesłanie, oczekiwaną reakcję pierwszych odbiorców, teologię biblijną i zastosowanie. Zobacz [archiwalny przykład Łk 1:67–80 (Benedictus)](5w5/%C5%81k/%C5%81k%201,67-80/%C5%81k%201,67-80%20-%205w5.docx).
- **5w5 księgi** wymaga lektury całości. Kontekst przedstawia okoliczności i cel powstania księgi. Przebieg myśli i związki między jej częściami należą do Struktury. Oba rodzaje 5w5 służą prezentacji w 3–5 minut.
- **Kazanie** rozwija przesłanie tej samej perykopy dla dzisiejszych słuchaczy. Opiera się na lekturze tekstu, sprawdzonym 5w5 i źródłach. Autor dobiera kompozycję, obrazy, tempo i sposób wezwania do odpowiedzi. Oddaje kazanie w DOCX.

W obu rodzajach 5w5 każdy punkt **Struktury** podaje zakres wersetów i główną myśl tej części, najlepiej w jednym zdaniu, najwyżej w dwóch. Kontrola szkieletu i DOCX sprawdza liczbę zdań. Recenzent ocenia, czy zwięzłe ujęcie zachowuje sens tekstu i związek między częściami.

W 5w5 całej księgi **Teologia biblijna** wyjaśnia jej główne wątki w świetle dzieła Chrystusa. **Zastosowanie** pokazuje, jak przesłanie księgi wpływa na różne decyzje i postawy. Recenzent sprawdza, czy jeden przykład nie przesłonił pozostałych ważnych wątków.

## Warsztat KEKS

[Warsztat kaznodziei](assets/KEKS.pdf) to połączone i skompresowane skany wydania 1 (3 Timothy, 2026, na podstawie *Dig & Discover Principles* WordPartners, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.pl)). PDF ma zakładki i warstwę OCR. Przy wątpliwościach sprawdź obraz strony. Piąta strona skanu jest pusta. Schemat z drukowanej strony 42 zamyka plik.

[Wspólna metoda KEKS](tools/keks_method.md) prowadzi od własnej lektury do odkrycia głównej myśli, tonu i oczekiwanej przemiany. Przed zastosowaniem sprawdź wnioski w świetle całej Biblii i wróć do przekonań, które wnosisz do lektury.

Zasady pracy agentów opisuje [`AGENTS.md`](AGENTS.md), wymagania wobec treści [standard 5w5](tools/styl_5w5.md) i [standard kazania](tools/keks_zasady.md), a kolejność pracy skille w [`.agents/skills`](.agents/skills).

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

Opcja `--dry-run` sprawdza odnośnik. Pomiń ją, kiedy chcesz zapisać brakujący `Bible.md`.

```text
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26" --dry-run
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm" --dry-run
```

Poniższe przykłady zakładają, że przygotowano już wskazane katalogi i pliki dla danego etapu. Podstaw ścieżkę własnego katalogu roboczego w miejsce `/tmp/…`. W nowej pracy `Commentary.md` zawiera [metrykę z deklaracją Priority i osobnymi wyciągami](.agents/skills/extract-5w5-sources/SKILL.md). Dobór i kolejność komentarzy sprawdź w Logos. Opcja `--commentary` służy wyłącznie do porównania z jednym eksportem w fazie `--phase sources`.

Kontrola 5w5 obejmuje źródła, roboczy szkielet z uzasadnieniami i gotowy konspekt. Ostatnie polecenie eksportuje samą treść DOCX. Przed użyciem eksportu jako nowego szkieletu uzupełnij notatki z lektury.

```text
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase sources
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase outline --document "/tmp/…/szkielet.md"
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26"
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --export-outline "/tmp/…/konspekt.md"
```

Kontrola kazania obejmuje podstawę w katalogu 5w5, `szkielet.md` i DOCX kazania z czytaniem EIB oraz cytatami. Ostatnie polecenie zapisuje tekst kazania do recenzji.

```text
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase sources
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase outline
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10"
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --export-text "/tmp/…/kazanie.md"
```

Do diagnozy dawnych prac służy osobny tryb. Zgłasza m.in. brak deklaracji Priority i pozwala rozpoznać czytanie podpisane BW lub EKU bez potwierdzania jego brzmienia. Cytaty bez oznaczenia przekładu nadal porównuje z EIB. Wynik tej diagnozy nie potwierdza gotowości nowej pracy.

```text
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --archive-review
python3 tools/qa_sermon.py "kazania/Dz/Dz 20,17-38" --archive-review
```

Walidatory rozróżniają `BŁĄD` (kod wyjścia 1), `OSTRZEŻENIE` (do usunięcia albo uzasadnienia) i `RECENZJA` (kwestia do oceny). Liczba słów i czas są orientacyjne. Sens, ton, wierność źródłom i siłę prozy ocenia recenzent przed pisaniem i po nim.

## Testy

Skrypty korzystają wyłącznie ze standardowej biblioteki Pythona.

```text
python3 -m unittest discover -s tests -v
```

Testy obejmują parser zakresów i całych ksiąg, wybór sekcji komentarza, dokładność źródeł, czytnik DOCX oraz mutacje reguł szkieletu, konspektu i kazania. Źródła fragmentu `5w5/2Tm/2Tm 2,20-26` i oba wzory z `tools/` są próbkami regresyjnymi.
