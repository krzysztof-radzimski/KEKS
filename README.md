<p align="center">
  <img src="assets/logo.svg" alt="Logo 5w5" width="160">
</p>

# 5w5

**Pięć najważniejszych punktów o fragmencie Biblii — do przeczytania w pięć minut.**

## Cel

Projekt służy do tworzenia zwartych, polskojęzycznych opracowań fragmentów Biblii na wysokim poziomie egzegetycznym i teologicznym. Każdy tekst pokazuje kontekst, ruch myśli, główne przesłanie i oczekiwaną reakcję pierwszych odbiorców, miejsce fragmentu w teologii biblijnej oraz uzasadnione zastosowanie współczesne.

Opracowanie nie jest kazaniem ani rozważaniem dewocyjnym. Finalny `5w5.md` ma zwykle 650–850 słów bez nagłówków.

## Źródła prawdy

- [`Bible.json`](Bible.json) — dokładne brzmienie Biblii w przekładzie dosłownym EIB;
- [`Commentary.md`](Commentary.md) — egzegeza, kontekst historyczno-literacki, struktura i główne wnioski teologiczne;
- [`tools/styl_5w5.md`](tools/styl_5w5.md) — wspólny standard autora i recenzenta;
- [`AGENTS.md`](AGENTS.md) — twarde granice oraz routing workflow.

Jeżeli komentarz nie daje podstaw do rzetelnego opracowania wskazanego fragmentu, workflow zatrzymuje się i wskazuje brak. Nie zastępuje go domysłem ani internetowym komentarzem.

## Struktura fragmentu

Każdy fragment ma katalog wewnątrz katalogu księgi:

```text
2Tm/
└── 2Tm 2,20-26/
    ├── Bible.md
    ├── Commentary.md
    └── 5w5.md
```

- `Bible.md` zawiera znakowo wierny tekst wskazanego zakresu;
- `Commentary.md` jest adekwatnym, dosłownym wyciągiem z komentarza głównego;
- `5w5.md` zawiera dokładnie pięć części: Kontekst, Struktura, GMF + ORPS, Teologia biblijna i Zastosowanie.

Nazwy katalogów używają przecinka i zwykłego łącznika (`2Tm 2,20-26`). Odnośniki wewnątrz `5w5.md` używają dwukropka i półpauzy (`2Tm 2:20–26`).

## Workflow

Całość ma trzy fazy i bramkę po każdej z nich.

1. **Źródła** — skill [`extract-5w5-sources`](.agents/skills/extract-5w5-sources/SKILL.md) waliduje odnośnik, wydobywa `Bible.md` i roboczy `Commentary.md`; autor ogranicza wyciąg i uruchamia QA źródeł.
2. **Szkielet przed prozą** — skill [`write-5w5`](.agents/skills/write-5w5/SKILL.md) ustala w strukturze docelowego pliku funkcje części, GMF, ORPS, kotwice tez, powiązania kanoniczne i kierunek zastosowania. Bramka semantyczna działa, zanim powstaną pełne akapity, a zatwierdzony szkielet otrzymuje tymczasową migawkę poza repozytorium.
3. **Redakcja i QA** — tekst powstaje sekcja po sekcji ze wspólną samokontrolą, przechodzi walidator mechaniczny, ograniczony przegląd dryfu wobec migawki i źródeł oraz końcową lekturę całego dokumentu.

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

Wydobycie źródeł dla nowego katalogu:

```text
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "2Tm 2,20-26"
```

Skrypt celowo odmawia nadpisania istniejących plików bez `--force`. Tej opcji wolno użyć dopiero po przeczytaniu istniejącej zawartości i na polecenie wymagające jej zastąpienia.

Trzy zakresy kontroli:

```text
python3 tools/qa_5w5.py "2Tm/2Tm 2,20-26" --phase sources
python3 tools/qa_5w5.py "2Tm/2Tm 2,20-26" --phase outline
python3 tools/qa_5w5.py "2Tm/2Tm 2,20-26" --phase final
```

Przy korekcie istniejącego opracowania kompletny plan pozostaje poza repozytorium i jest sprawdzany bez nadpisywania tekstu docelowego:

```text
python3 tools/qa_5w5.py "2Tm/2Tm 2,20-26" --phase outline \
  --document "/bezpieczny/katalog/outline.md"
```

Walidator rozróżnia:

- `BŁĄD` — naruszenie twarde, kod wyjścia 1;
- `OSTRZEŻENIE` — heurystyka wymagająca oceny, bez blokowania kodem wyjścia;
- `RECENZJA` — kwestia semantyczna, której skrypt uczciwie nie potrafi zatwierdzić.

Bramka przechodzi po kodzie 0, świadomym rozstrzygnięciu każdego ostrzeżenia oraz — dla szkieletu i tekstu finalnego — werdykcie semantycznym `PRZESZEDŁ`. Po poprawkach wymagana jest ponowna kontrola mechaniczna i semantyczna.

Automat sprawdza m.in. nazwy i zakres, dokładność `Bible.md`, dosłowność zachowanych fragmentów komentarza, strukturę `5w5.md`, GMF i ORPS, pełne oraz skrócone listy odnośników, cytaty powiązane z odnośnikiem oraz objętość. Nie potwierdza poprawności egzegezy, zasadności kotwic, teologii biblijnej ani zastosowania — temu służy bramka semantyczna skillu.

## Testy

Skrypty korzystają wyłącznie ze standardowej biblioteki Pythona. Pełny zestaw testów:

```text
python3 -m unittest discover -s tests -v
```

Testy obejmują parser zakresów, wybór sekcji komentarza, pusty lub nieciągły rozdział, dokładność źródeł oraz mutacje najważniejszych reguł finalnego dokumentu. Istniejący fragment `2Tm 2,20-26` jest próbką regresyjną i nie jest modyfikowany przez testy.
