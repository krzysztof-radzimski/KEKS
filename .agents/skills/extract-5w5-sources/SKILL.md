---
name: extract-5w5-sources
description: Wydobywa tekst fragmentu z projektowego Bible.json oraz prowadzi przygotowanie wyciągu z Logos. Używaj dla źródeł 5w5 lub kazania, generowania Bible.md, przygotowania Commentary.md albo sprawdzania odnośnika biblijnego.
---

# Wydobywanie źródeł 5w5

To jest faza źródłowa. Dalsze fazy prowadzi `$write-5w5` dla opracowania pięciominutowego lub `$write-sermon` dla kazania. Ekstraktor zapisuje domyślnie w `5w5/<KSIĘGA>/<FRAGMENT>/`. Dla kazania dodaj `--output-root kazania` do komend ekstraktora, także przy podglądzie, a w kroku 6 użyj `python3 tools/qa_sermon.py "kazania/<KSIĘGA>/<FRAGMENT>" --phase sources`.

## Procedura

1. Pracuj z katalogu głównego repozytorium zawierającego `Bible.json`. Uruchom podgląd odnośnika.

   ```bash
   python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26" --dry-run
   ```

2. Sprawdź znormalizowany odnośnik i liczbę wersetów. Przeczytaj w `Bible.json` fragment z bezpośrednim kontekstem. Oceń, czy istniejący sprawdzony wyciąg dla tego zakresu wystarcza do zlecenia. Przy przygotowaniu lub uzupełnieniu komentarza użyj wbudowanego skillu `logos-research` w aplikacji desktopowej Logos. Przeczytaj całą sekcję obejmującą perykopę. Oceń granice fragmentu i wystarczalność materiału.
3. Wydobądź brakujący `Bible.md` poniższą komendą.

   ```bash
   python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26"
   ```

4. Jeśli pliki już istnieją, przeczytaj ich zawartość oraz diff i ogranicz zmiany do zakresu polecenia. `--force` jest dopuszczalne po wyraźnym poleceniu zastąpienia istniejących źródeł. Porównaj `Bible.md` z zakresem w `Bible.json`.
5. Kiedy przygotowujesz komentarz, zapisz w `Commentary.md` potrzebny materiał. Przenieś tekst z Logos przez schowek lub Print/Export zgodnie ze skillem. Zachowaj oryginalne brzmienie, język, nagłówki i kolejność. Umieszczaj `[…]` w osobnym wierszu w każdym miejscu cięcia. Dodaj metrykę źródła z adresem w Logos oraz stronami z wydania lub nazwą sekcji.

   ```markdown
   # Wyciąg z komentarza — 2Tm 2,20–26

   > Źródło — <autor, tytuł, wydanie, strony lub sekcja, adres zasobu w Logos>.
   > Pominięcia oznaczono `[…]`.
   ```

6. Gdy polecenie obejmuje komplet źródeł, uruchom bramkę źródłową właściwą dla wybranego trybu. Wyciąg nowy lub uzupełniony porównaj z materiałem w Logos. Przy ponownym użyciu sprawdzonego wyciągu porównaj kopię z zachowanym wyciągiem, w tym z jego metryką.

   ```bash
   python3 tools/qa_5w5.py "5w5/<KSIĘGA>/<FRAGMENT>" --phase sources
   ```

   Jeśli masz źródłowy eksport w Markdown poza repozytorium, przekaż do bramki `--commentary "<ścieżka do eksportu>"` na potrzeby znakowego porównania. Jeżeli nazwa księgi w eksporcie jest niestandardowa, dodaj także `--commentary-alias`.

## Zachowanie skryptu

Skrypt przyjmuje pojedynczy werset, zakres między rozdziałami lub cały rozdział. Odczytuje zakres niezależnie od kolejności kluczy w `Bible.json`, sprawdza jego kompletność i zapisuje `Bible.md` w katalogu fragmentu. Domyślnym katalogiem nadrzędnym jest `5w5`. Opcja `--output-root` wskazuje inny, np. `kazania`.

Jeżeli masz eksport komentarza w Markdown z zakresami w nagłówkach, możesz wydobyć też roboczy `Commentary.md`. Skrypt wybierze najmniejszą sekcję lub zestaw sekcji obejmujących cały fragment. Dopisz `--commentary-alias` tylko wtedy, gdy skrypt nie rozpoznaje nazwy księgi.

```bash
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "2Tm 2,20-26" --commentary "/ścieżka/do/eksportu.md" --dry-run
```

Po podglądzie możesz uruchomić tę samą komendę bez `--dry-run` dla nowego kompletu źródeł. Następnie skróć roboczy wyciąg i uzupełnij jego metrykę. Gdy nagłówki eksportu nie opisują zakresów, przygotuj wyciąg z sekcji odczytanej w Logos.

Jeżeli w bibliotece brakuje materiału wystarczającego dla badanego fragmentu, wskaż dokładnie, którego zakresu lub zagadnienia brakuje.
