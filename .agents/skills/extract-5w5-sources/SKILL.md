---
name: extract-5w5-sources
description: Przygotowuje źródła fragmentu albo całej księgi w katalogu 5w5, czyli Bible.md z projektowego Bible.json i Commentary.md z wyciągami komentarzy z Logos. Używaj przy źródłach 5w5 i kazania, sprawdzaniu odnośnika biblijnego oraz uzupełnianiu wyciągu.
---

# Źródła perykopy lub księgi

Źródła fragmentu leżą w `5w5/<SKRÓT>/<FRAGMENT>/`. Z tych samych plików korzysta kazanie. Pracuj z katalogu głównego repozytorium.

## Procedura

1. Sprawdź odnośnik bez zapisu:

   ```bash
   python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26" --dry-run
   ```

   Dla 5w5 całej księgi podaj sam skrót, np. `"2Tm"`. Jeżeli zamówiono wyłącznie sprawdzenie odnośnika, podaj wynik podglądu i zakończ bez zapisu i bez Logos.

2. Sprawdź znormalizowany odnośnik i liczbę wersetów. Zanim otworzysz zarysy komentarzy, przeczytaj tekst z `Bible.json` lub sprawdzonego `Bible.md` według `tools/keks_method.md`. Przy fragmencie zbadaj sąsiedztwo i granice, przy księdze przeczytaj ją partiami do końca. Zapisz raz w `<TEMP>` obserwacje o gatunku, zwrotach, tonie i sytuacji oraz pytania o zamysł autora. Przekaż je do dalszej pracy, jeśli zlecenie obejmuje opracowanie.
3. Gdy brak `Bible.md`, wydobądź go tą samą komendą bez `--dry-run`. Istniejących plików nie zastępuj. Opcji `--force` użyj tylko na wyraźne polecenie zastąpienia źródeł.
4. Wybierz komentarze według reguły 2 z `AGENTS.md`. Porównaj swoje obserwacje z materiałem właściwym dla zakresu. Szukaj też świadectw, które mogłyby zmienić pierwszą interpretację.
   - we wstępie zarys księgi oraz części o autorze, czasie powstania, adresatach, okazji i celu księgi;
   - w sekcji obejmującej perykopę jej strukturę i podsumowanie, np. `Form/Structure/Setting` i `Explanation` w Word Biblical Commentary;
   - dopiero potem objaśnienia wersetów perykopy, np. `Comment`. Gdy jednostka komentarza jest szersza od perykopy, z jej pozostałych wersetów bierz tylko to, czego wymagają granice i tok myśli.

   Przy ponownym użyciu sprawdź zakres, metrykę, pokrycie spornych kwestii i pochodzenie komentarzy. Brak deklaracji w dawnym wyciągu wymaga sprawdzenia Priority w Logos przed użyciem do nowej pracy. Nie odtwarzaj priorytetu z kolejności plików lub popularności serii. Rozbieżności i istotne luki odnotuj poza cytowanym materiałem. Przy trudnych pytaniach stosuj regułę 3 z `AGENTS.md`.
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

Przywołane wydarzenie z innej księgi przeczytaj w kontekście w `Bible.json`. Sprawdź, co rzeczywiście łączy je z powstaniem badanego pisma. Przy spornym pojęciu poszukaj w komentarzach objaśnienia jego znaczenia dla ówczesnych ludzi. Oddziel świadectwo o ich praktyce od oceny autora i od rekonstrukcji komentatora.

Z objaśnień perykop dobierz potrzebne świadectwa sytuacji, celu, przejść między blokami, zmian tonu i miejsc, które podważają syntezę. Gdy źródła nie rozstrzygają danej kwestii, wskaż brak w raporcie. Ekstraktor nie przyjmuje `--commentary` dla całej księgi, więc wyciąg przygotuj z tekstu skopiowanego z Logos.

## Format plików

`Bible.md` tworzy wyłącznie ekstraktor i nie edytujesz go ręcznie. Zawiera nagłówek z odnośnikiem, wiersz „EIB, przekład dosłowny” i wszystkie wersety z pogrubionymi numerami, w brzmieniu i kolejności z `Bible.json`. Przy kilku rozdziałach ma też ich nagłówki.

`Commentary.md` zaczyna się od tytułu i preambuły:

```markdown
# Wyciąg z komentarza – 2Tm 2,20–26

> Źródło – <autor>, *<tytuł>*, <seria i tom> (<wydawca i rok>), <strony lub sekcja>, <adres zasobu w Logos>.
> Źródło – <drugi komentarz w tym samym układzie>.
> Źródło – <trzeci komentarz w tym samym układzie>.
> Priority – 3
> Pominięcia oznaczono `[…]`.
```

- Każdy wykorzystany komentarz ma własny wiersz `Źródło`, w kolejności karty Priority, a komentarze pomocnicze po nich. Nazwisko autora stoi przed tytułem zapisanym kursywą, bo bramka kazania odczytuje stąd nazwiska.
- Wpisz po ostatnim źródle `> Priority – N`, gdzie N oznacza, ile **pierwszych** pozycji pochodzi z Priority. Gdy pasujących jest mniej niż trzy, podaj faktyczną liczbę i konkretny powód po kolejnej półpauzie, np. `> Priority – 2 – Tylko dwa tomy z karty obejmują wskazany fragment.` Sprawdź to w bibliotece. Potrzebne są co najmniej dwa różne komentarze łącznie. Gdy brakuje podstawy, opisz lukę. Bramka kontroluje deklarację i powiązanie z wyciągami. Dostępność, kolejność i wierność ocenia się w Logos.
- Wyciąg z każdego komentarza poprzedza nagłówek `## <autor>, *<tytuł>* (<seria>)`. Powtórz dokładnie autora i tytuł z metryki, zachowaj kolejność. Pod nim umieść rzeczywisty wyciąg. Użyj poziomów od `###` dla śródtytułów (np. `### Introduction` przed sekcją perykopy).
- Zachowaj oryginalne brzmienie, język, nagłówki, kolejność i oznaczenia wersetów, np. z sekcji `Form/Structure/Setting`, `Comment` i `Explanation`. Każde cięcie oznacz `[…]` w osobnym wierszu.
- Do samej oceny dawnego wyciągu bez deklaracji użyj `--archive-review`. Może on wskazywać wersję repozytorium i sekcję zachowanego eksportu. Nie dopisuj deklaracji bez weryfikacji.

## Eksport w Markdown

Gdy eksport komentarza ma zakresy wersetów w nagłówkach, ekstraktor przygotuje roboczy wyciąg z najmniejszej sekcji albo zestawu sekcji obejmujących fragment. Każdy eksport kieruj do osobnego katalogu w `<TEMP>`:

```bash
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "2Tm 2,20-26" --commentary "/ścieżka/do/eksportu.md" --output-root "<TEMP>/mounce"
```

Ekstraktor czyta jeden eksport naraz. Porównanie znakowe z opcjami `--phase sources --commentary "<eksport>"` (ewentualnie `--commentary-alias "<nazwa>"`) dotyczy pojedynczego wyciągu przed dodaniem własnych nagłówków. Dla powyższego przykładu katalogiem bramki jest `<TEMP>/mounce/2Tm/2Tm 2,20-26`, a jej katalogiem głównym z `Bible.json` pozostaje repozytorium. Dopiero po porównaniu dodaj nagłówki i przenieś wybrane fragmenty do wspólnego `Commentary.md`. Przy braku zakresów w nagłówkach sprawdź brzmienie w otwartej sekcji Logos. Kontrolę gotowych źródeł z kroku 6 wykonaj bez `--commentary`.
