---
name: extract-5w5-sources
description: Przygotowuje źródła fragmentu albo całej księgi w katalogu 5w5, czyli Bible.md z projektowego Bible.json i Commentary.md z wyciągami komentarzy z Logos. Używaj przy źródłach 5w5 i kazania, sprawdzaniu odnośnika biblijnego oraz uzupełnianiu wyciągu.
---

# Źródła fragmentu

Źródła fragmentu leżą w `5w5/<SKRÓT>/<FRAGMENT>/`. Z tych samych plików korzysta kazanie. Pracuj z katalogu głównego repozytorium.

## Procedura

1. Sprawdź odnośnik bez zapisu:

   ```bash
   python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26" --dry-run
   ```

   Dla 5w5 całej księgi podaj sam skrót, np. `"2Tm"`.

2. Sprawdź znormalizowany odnośnik i liczbę wersetów. Przy fragmencie przeczytaj go z bezpośrednim kontekstem w `Bible.json` i oceń granice perykopy.
3. Gdy brak `Bible.md`, wydobądź go tą samą komendą bez `--dry-run`. Istniejących plików nie zastępuj. Opcji `--force` użyj tylko na wyraźne polecenie zastąpienia źródeł.
4. Wybierz komentarze według reguły 2 z `AGENTS.md`. W każdym czytaj najpierw części o budowie tekstu, bo gotowe podziały oszczędzają pracę nad Strukturą:
   - we wstępie zarys księgi oraz części o autorze, czasie powstania, adresatach, okazji i celu księgi;
   - w sekcji obejmującej perykopę jej strukturę i podsumowanie, np. `Form/Structure/Setting` i `Explanation` w Word Biblical Commentary;
   - dopiero potem objaśnienia wersetów perykopy, np. `Comment`. Gdy jednostka komentarza jest szersza od perykopy, z jej pozostałych wersetów bierz tylko to, czego wymagają granice i tok myśli.

   Istniejący wyciąg wystarczy, gdy jego metryka, treść i zakres pokrywają zlecenie. Oceń, czy materiał wystarcza do rzetelnej interpretacji.
5. Zapisz albo uzupełnij `Commentary.md` według formatu niżej. Tekst z Logos przenieś przez schowek albo Print/Export zgodnie ze skillem `logos-research`.
6. Uruchom bramkę źródłową:

   ```bash
   python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --phase sources
   ```

## Komentarze pomocnicze

Gotowe zarysy i ujęcia przesłania mają też serie spoza karty Priority. Mogą uzupełnić wyciąg, ale nie liczą się do trzech komentarzy z reguły 2 `AGENTS.md`. Tomy znajdziesz w Library wyszukiwaniem `series:"<nazwa serii>"`:

| Seria w Library | Co daje |
| --- | --- |
| Teach the Text Commentary Series | w każdej jednostce `Big Idea`, `Key Themes`, `Outline/Structure` i `The Text in Context`; jednostka bywa szersza od perykopy |
| Logos Research Commentaries (dawna Lexham Research Commentary) | we wstępie `Message` i `Structure`, w jednostce `Overview`, `Structure`, `Place within the Book`, `Place within the Canon` oraz `Issues at a Glance` ze stanowiskami komentarzy |
| Life Application Bible Commentary i jednotomowy Life Application New Testament Commentary | we wstępie `Occasion and Purpose`, `Message` i `Outline`; przy wersetach przeważa zastosowanie, więc nie służą do szczegółowej egzegezy |

Gotowy zarys sprawdź w `Bible.md`, zanim go użyjesz. Zarysy różnią się szczegółowością i zawierają błędy: zarys 2Tm w Logos Research Commentaries daje części „Thanksgiving and Encouragement” zakres 1:1–18, choć 1:1–2 to pozdrowienie. `Issues at a Glance` pomaga zawęzić pytania do Study Assistant w trybie Research.

## Cała księga

Dla 5w5 całej księgi wpisz w Passage Guide samą księgę, np. `2 Tim`, i weź komentarze z karty Priority według reguły 2 z `AGENTS.md`. Z każdego wstępu wybierz części wymienione w kroku 4 oraz omówienie przesłania. Do Kontekstu zbierz ustalenia o sytuacji autora i pierwszych odbiorców, okolicznościach powstania księgi i realiach epoki, które je wyjaśniają (§2 „5w5 całej księgi” w `tools/styl_5w5.md`). Sprawdź to również przy ponownym użyciu wyciągu.

Z objaśnień poszczególnych perykop dobierz tylko te, które dokumentują okoliczności powstania księgi lub objaśniają teksty programowe, np. wypowiedź autora o celu. Gdy źródła nie rozstrzygają danej kwestii, wskaż brak w raporcie. Ekstraktor nie przyjmuje `--commentary` dla całej księgi, więc wyciąg przygotuj z tekstu skopiowanego z Logos.

## Format plików

`Bible.md` tworzy wyłącznie ekstraktor i nie edytujesz go ręcznie. Zawiera nagłówek z odnośnikiem, wiersz „EIB, przekład dosłowny” i wszystkie wersety z pogrubionymi numerami, w brzmieniu i kolejności z `Bible.json`. Przy kilku rozdziałach ma też ich nagłówki.

`Commentary.md` zaczyna się od tytułu i preambuły:

```markdown
# Wyciąg z komentarza – 2Tm 2,20–26

> Źródło – <autor>, *<tytuł>*, <seria i tom> (<wydawca i rok>), <strony lub sekcja>, <adres zasobu w Logos>.
> Źródło – <kolejny komentarz w tym samym układzie>.
> Pominięcia oznaczono `[…]`.
```

- Każdy wykorzystany komentarz ma własny wiersz `Źródło`, w kolejności karty Priority, a komentarze pomocnicze po nich. Nazwisko autora stoi przed tytułem zapisanym kursywą, bo bramka kazania odczytuje stąd nazwiska.
- Wyciąg z każdego komentarza poprzedza nagłówek `## <autor>, *<tytuł>* (<seria>)`. Część wstępu księgi idzie pod nim jako `### Introduction`, przed sekcją perykopy.
- Zachowaj oryginalne brzmienie, język, nagłówki, kolejność i oznaczenia wersetów, np. z sekcji `Form/Structure/Setting`, `Comment` i `Explanation`. Każde cięcie oznacz `[…]` w osobnym wierszu.
- Wyciąg archiwalny może wskazywać wersję repozytorium i sekcję zachowanego eksportu.

## Eksport w Markdown

Gdy eksport komentarza ma zakresy wersetów w nagłówkach, ekstraktor przygotuje roboczy wyciąg z najmniejszej sekcji albo zestawu sekcji obejmujących fragment. Każdy eksport kieruj do osobnego katalogu w `<TEMP>`:

```bash
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "2Tm 2,20-26" --commentary "/ścieżka/do/eksportu.md" --output-root "<TEMP>/mounce"
```

Ekstraktor czyta jeden eksport naraz. Wyciąg z każdego komentarza skróć, poprzedź jego nagłówkiem `##` i przenieś do `Commentary.md` fragmentu w kolejności preambuły. Gdy nagłówki eksportu nie opisują zakresów, przygotuj wyciąg z sekcji odczytanej w Logos. Bramka z opcją `--commentary "<eksport>"` (i w razie potrzeby `--commentary-alias "<nazwa>"`) porównuje wyciąg znakowo tylko wtedy, gdy pochodzi z jednego eksportu i nie ma dodanych nagłówków.
