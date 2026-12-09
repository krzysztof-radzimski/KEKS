<p align="center">
  <img src="assets/logo.svg?ID=1" alt="Logo KEKS" width="160">
</p>

# KEKS

**Kazania ekspozycyjne i pięciominutowe opracowania fragmentów Biblii (5w5) po polsku.**

## Cel

KEKS pomaga przygotować [kazanie ekspozycyjne](#kazania-ekspozycyjne-keks) i [krótkie studium biblijne 5w5](#workflow-5w5). Obie formy korzystają z tekstu EIB i komentarzy z biblioteki Logos.

Kazanie prowadzi słuchacza tokiem perykopy od czytania przez objaśnienie tekstu do odpowiedzi. Opracowanie 5w5 pokazuje kontekst, ruch myśli, główne przesłanie i oczekiwaną reakcję pierwszych odbiorców, miejsce fragmentu w teologii biblijnej oraz współczesne zastosowanie.

Finalny `5w5.md` ma zwykle 650–850 słów bez nagłówków. `5w5.pdf` przedstawia tę samą treść w formie jednostronicowego konspektu A4 do prezentacji trwającej 3–5 minut.

## Źródła prawdy

- [`Bible.json`](Bible.json) — dokładne brzmienie Biblii w przekładzie dosłownym EIB.
- Biblioteka Logos — kilka komentarzy z serii, którym użytkownik nadał priorytet (Passage Guide → Priority), do egzegezy, kontekstu historyczno-literackiego, struktury i wniosków teologicznych. Trudne pytania wspiera Study Assistant w trybie Research, a jego tropy sprawdza się w komentarzach. Każdy fragment ma własny wyciąg z informacją o źródłach.
- [`tools/styl_5w5.md`](tools/styl_5w5.md) — wspólny standard autora i recenzenta.
- [`AGENTS.md`](AGENTS.md) — twarde granice oraz routing workflow.

Jeżeli komentarze nie dają podstaw do rzetelnego opracowania wskazanego fragmentu, wskaż brakujący materiał.

## Struktura fragmentu 5w5

Opracowania 5w5 leżą w katalogu `5w5`, a kazania w katalogu `kazania`. Każdy fragment ma katalog wewnątrz katalogu księgi:

```text
5w5/
└── 2Tm/
    └── 2Tm 2,20-26/
        ├── Bible.md
        ├── Commentary.md
        ├── 5w5.md
        └── 5w5.pdf
```

- `Bible.md` zawiera znakowo wierny tekst wskazanego zakresu.
- `Commentary.md` zawiera dosłowne wyciągi z wykorzystanych komentarzy i ich metrykę.
- `5w5.md` zawiera pięć części. Są to Kontekst, Struktura, GMF + ORPS, Teologia biblijna i Zastosowanie.
- `5w5.pdf` zawiera dwukolumnową tabelę z sześcioma wierszami, w tym osobne wiersze głównego przesłania i oczekiwanej reakcji pierwszych odbiorców. [Przykładowy konspekt 2Tm 2:20–26](5w5/2Tm/2Tm%202,20-26/2Tm%202,20-26%20-%205w5.pdf).

Nazwy katalogów używają przecinka i zwykłego łącznika (`2Tm 2,20-26`). Odnośniki wewnątrz `5w5.md` używają dwukropka i półpauzy (`2Tm 2:20–26`).

## Workflow 5w5

Całość ma trzy fazy i bramkę po każdej z nich.

1. **Źródła** — skill [`extract-5w5-sources`](.agents/skills/extract-5w5-sources/SKILL.md) prowadzi wydobycie `Bible.md` oraz przygotowanie i weryfikację lokalnego wyciągu z Logos.
2. **Szkielet przed prozą** — skill [`write-5w5`](.agents/skills/write-5w5/SKILL.md) ustala w strukturze docelowego pliku funkcje części, GMF, ORPS, kotwice tez, powiązania kanoniczne i kierunek zastosowania. Bramka semantyczna działa, zanim powstaną pełne akapity, a zatwierdzony szkielet otrzymuje tymczasową migawkę poza repozytorium.
3. **Redakcja i QA** — tekst powstaje sekcja po sekcji ze wspólną samokontrolą. Autor przygotowuje konspekt z [szablonu Typst](tools/5w5.typ), porównuje go z Markdown i sprawdza jego wygląd. Końcowy przegląd porównuje oba pliki ze źródłami i zatwierdzonym szkieletem.

Przy nowym fragmencie szkielet powstaje w docelowym `5w5.md`. Przy korekcie istniejącego opracowania bieżąca proza pozostaje na miejscu, a plan i migawka bazowa trafiają do zweryfikowanego katalogu tymczasowego poza repozytorium; do pliku wracają wyłącznie zmiany objęte poleceniem. Przed edycją workflow zapisuje także wynik walidacji bazowej. Twardy błąd spoza zamówionego zakresu wymaga decyzji o jego rozszerzeniu — workflow nie poprawia go po cichu ani nie ogłasza pełnego przejścia QA z pozostawionym błędem.

Dla pełnego opracowania wystarczy polecenie:

```text
Przygotuj 5w5 dla 2Tm 2,20-26.
```

Skill `$write-5w5` prowadzi cały przebieg i wywołuje pomocniczy skill źródłowy. Sam `$extract-5w5-sources` służy wtedy, gdy potrzebne są wyłącznie `Bible.md` i `Commentary.md`.

## Narzędzia

Podgląd dopasowania bez zapisu:

```text
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "2Tm 2,20-26" --dry-run
```

Wydobądź tekst biblijny do nowego katalogu. Domyślnie powstaje on w `5w5/<KSIĘGA>/<FRAGMENT>/`, tutaj w `5w5/2Tm/2Tm 2,20-26/`.

```text
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "2Tm 2,20-26"
```

Autor przygotowuje `Commentary.md` z sekcji przeczytanej w Logos. Gdy ma eksport w Markdown z zakresami w nagłówkach, może podać go przez `--commentary` w ekstraktorze i walidatorze. `--force` służy wyłącznie do zamówionego zastąpienia istniejących plików.

Trzy zakresy kontroli:

```text
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase sources
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase outline
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase final
```

Przy korekcie istniejącego opracowania kompletny plan pozostaje poza repozytorium i jest sprawdzany bez nadpisywania tekstu docelowego:

```text
python3 tools/qa_5w5.py "5w5/2Tm/2Tm 2,20-26" --phase outline \
  --document "/bezpieczny/katalog/outline.md"
```

Walidator rozróżnia:

- `BŁĄD` — naruszenie twarde, kod wyjścia 1;
- `OSTRZEŻENIE` — heurystyka wymagająca oceny, bez blokowania kodem wyjścia;
- `RECENZJA` — kwestia semantyczna, której skrypt uczciwie nie potrafi zatwierdzić.

Bramka przechodzi po kodzie 0, świadomym rozstrzygnięciu każdego ostrzeżenia oraz — dla szkieletu i tekstu finalnego — werdykcie semantycznym `PRZESZEDŁ`. Po poprawkach wymagana jest ponowna kontrola mechaniczna i semantyczna.

Automat sprawdza m.in. nazwy i zakres, dokładność `Bible.md`, metrykę wyciągu, strukturę `5w5.md`, odnośniki, cytaty i objętość. Faza `final` sprawdza też obecność `5w5.pdf` i jego nagłówek. Znakowe porównanie wyciągu z eksportem wymaga opcji `--commentary`. Wierność źródłom, interpretację i zgodność PDF z Markdown sprawdza się podczas odrębnej recenzji.

## Kazania ekspozycyjne KEKS

```text
Użyj $write-sermon i przygotuj kazanie ekspozycyjne do Jo 3:1–10.
```

[Skill autora](.agents/skills/write-sermon/SKILL.md) prowadzi od tekstu EIB i lokalnego wyciągu z Logos przez `szkielet.md`, recenzję planu i redakcję `Kazanie.md` do końcowego przeglądu. Możesz zamówić sam szkielet. [Standard KEKS](tools/keks_zasady.md) opisuje zasady pracy nad kontekstem, strukturą, przesłaniem i reakcją pierwszych odbiorców, teologią biblijną oraz zastosowaniem.

Pliki kazania do powyższej perykopy trafiają do `kazania/Jo/Jo 3,1-10/`. Przy pracy ze źródłami bezpośrednio z terminala użyj wspólnego ekstraktora.

```bash
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "Jo 3,1-10" --output-root kazania --dry-run
```

Po sprawdzeniu zakresu uruchom polecenie bez `--dry-run` i dodaj `Commentary.md` z metryką Logos. Gotowy katalog sprawdzisz przez

```bash
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase sources
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase outline
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase final
```

Faza finalna porównuje także pełne czytanie i oznaczone cytaty z `Bible.json` oraz podaje orientacyjny czas z czytaniem. Kazanie nie przytacza komentatorów, dlatego bramka zgłasza błąd, gdy proza wymienia autora z metryki `Commentary.md`. Ostrzega też przed słowami „komentator”, „komentarz”, „egzegeta” i „wykład” oraz przed formułką na otwarcie, zapowiedziami w rodzaju „zauważcie”, etykietami w rodzaju „mój wniosek” i pytaniami z gotową odpowiedzią. Sens, wierność ekspozycji oraz siłę i rejestr prozy ocenia recenzja planu i prozy.

## Testy

Skrypty korzystają wyłącznie ze standardowej biblioteki Pythona. Pełny zestaw testów:

```text
python3 -m unittest discover -s tests -v
```

Testy obejmują parser zakresów, wybór sekcji komentarza, pusty lub nieciągły rozdział, dokładność źródeł oraz mutacje najważniejszych reguł finalnego dokumentu. Źródła istniejącego fragmentu `5w5/2Tm/2Tm 2,20-26` (`Bible.md` i `Commentary.md`) są próbką regresyjną i nie są modyfikowane przez testy.
