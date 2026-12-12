---
name: extract-5w5-sources
description: Przygotowuje źródła fragmentu w katalogu 5w5, czyli Bible.md z projektowego Bible.json i Commentary.md z wyciągami komentarzy z Logos. Używaj przy źródłach 5w5 i kazania, sprawdzaniu odnośnika biblijnego oraz uzupełnianiu wyciągu.
---

# Źródła fragmentu

Źródła fragmentu leżą w `5w5/<SKRÓT>/<FRAGMENT>/`. Z tych samych plików korzysta kazanie. Pracuj z katalogu głównego repozytorium.

## Procedura

1. Sprawdź odnośnik bez zapisu:

   ```bash
   python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26" --dry-run
   ```

2. Sprawdź znormalizowany odnośnik i liczbę wersetów. Przeczytaj fragment z bezpośrednim kontekstem w `Bible.json` i oceń granice perykopy.
3. Gdy brak `Bible.md`, wydobądź go tą samą komendą bez `--dry-run`. Istniejących plików nie zastępuj. Opcji `--force` użyj tylko na wyraźne polecenie zastąpienia źródeł.
4. Wybierz komentarze według reguły 2 z `AGENTS.md`. W Logos przeczytaj w każdym całą sekcję obejmującą perykopę, z jej strukturą i podsumowaniem, oraz części wstępu o autorze, czasie powstania, adresatach i celu księgi. Istniejący wyciąg wystarczy, gdy jego metryka, treść i zakres pokrywają zlecenie. Oceń, czy materiał wystarcza do rzetelnej interpretacji.
5. Zapisz albo uzupełnij `Commentary.md` według formatu niżej. Tekst z Logos przenieś przez schowek albo Print/Export zgodnie ze skillem `logos-research`.
6. Uruchom bramkę źródłową:

   ```bash
   python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --phase sources
   ```

## Format plików

`Bible.md` tworzy wyłącznie ekstraktor i nie edytujesz go ręcznie. Zawiera nagłówek z odnośnikiem, wiersz „EIB, przekład dosłowny” i wszystkie wersety z pogrubionymi numerami, w brzmieniu i kolejności z `Bible.json`. Przy kilku rozdziałach ma też ich nagłówki.

`Commentary.md` zaczyna się od tytułu i preambuły:

```markdown
# Wyciąg z komentarza — 2Tm 2,20–26

> Źródło — <autor>, *<tytuł>*, <seria i tom> (<wydawca i rok>), <strony lub sekcja>, <adres zasobu w Logos>.
> Źródło — <kolejny komentarz w tym samym układzie>.
> Pominięcia oznaczono `[…]`.
```

- Każdy wykorzystany komentarz ma własny wiersz `Źródło`, w kolejności karty Priority. Nazwisko autora stoi przed tytułem zapisanym kursywą, bo bramka kazania odczytuje stąd nazwiska.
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
