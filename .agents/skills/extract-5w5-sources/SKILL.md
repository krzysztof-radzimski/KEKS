---
name: extract-5w5-sources
description: Wydobywa i waliduje tekst wskazanego fragmentu z projektowego Bible.json oraz odnajduje najmniejszą sekcję lub zestaw sekcji głównego Commentary.md obejmujących ten fragment. Używaj przy tworzeniu lub odtwarzaniu katalogu źródłowego opracowania 5w5, generowaniu Bible.md, przygotowywaniu lokalnego Commentary.md albo sprawdzaniu poprawności odnośnika biblijnego.
---

# Wydobywanie źródeł 5w5

To jest faza źródłowa workflow. Przy tworzeniu kompletnego opracowania dalsze
fazy prowadzi `$write-5w5`, a wspólną normą autora i recenzenta jest
`tools/styl_5w5.md`.

## Procedura

1. Pracuj z katalogu głównego repozytorium zawierającego `Bible.json` i `Commentary.md`.
2. Uruchom najpierw podgląd:

   ```bash
   python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26" --dry-run
   ```

3. Sprawdź znormalizowany odnośnik, liczbę wersetów i wskazaną sekcję komentarza. Przed zapisem przeczytaj w `Bible.json` fragment z bezpośrednim kontekstem oraz cały zakres linii głównego `Commentary.md` wskazany przez podgląd. Oceń, czy granice perykopy i materiał komentarza rzeczywiście obejmują żądany zakres.
4. Jeśli dopasowanie jest poprawne, materiał wystarcza, a docelowe pliki jeszcze nie istnieją, wygeneruj je:

   ```bash
   python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py "2Tm 2,20-26"
   ```

5. Jeśli katalog lub którykolwiek plik już istnieje, nie uruchamiaj zapisu i nie używaj `--force`: przeczytaj bieżącą zawartość oraz diff, zwaliduj źródła i zmień tylko zakres objęty poleceniem. `--force` jest dopuszczalne wyłącznie po wyraźnym poleceniu zastąpienia istniejących źródeł. Brakujący plik przy obecnych ręcznych plikach zgłoś zamiast regenerować cały komplet.
6. Przeczytaj nowe albo istniejące pliki i porównaj `Bible.md` z zakresem w `Bible.json`.
7. Dla nowego wyciągu albo polecenia obejmującego redakcję źródeł potraktuj lokalny `Commentary.md` jako materiał roboczy. Skróć go do treści bezpośrednio dotyczącej fragmentu, zachowując oryginalne brzmienie, nagłówki i oznaczenia `[…]` w miejscach cięć. Przy samym sprawdzeniu lub punktowej korekcie istniejącego `5w5.md` nie zmieniaj lokalnego komentarza, chyba że bramka wykazała błąd źródła niezbędny do zakresu polecenia. Po ręcznym skróceniu zastąp automatyczną preambułę dokładnym zdaniem:

   ```markdown
   > Wyciąg z głównego `Commentary.md` dotyczący <ZAKRES>. Pominięcia oznaczono `[…]`.
   ```
8. Uruchom bramkę źródłową:

   ```bash
   python3 tools/qa_5w5.py "<KSIĘGA>/<FRAGMENT>" --phase sources
   ```

   Jeśli ekstraktor wymagał `--commentary-alias`, przekaż tę samą opcję bramce.

9. Jeśli użytkownik zamówił kompletne opracowanie, kontynuuj przez fazę
   szkieletu i redakcji opisaną w `$write-5w5`. Przy prośbie wyłącznie o źródła
   zakończ po ich kontroli.

## Zachowanie skryptu

Skrypt `scripts/extract_sources.py`:

- przyjmuje zapis z przecinkiem lub dwukropkiem, np. `2Tm 2,20-26` albo `2Tm 2:20-26`;
- obsługuje pojedynczy werset, cały rozdział i zakres między rozdziałami;
- sprawdza księgę, rozdziały i każdy werset w `Bible.json`;
- sortuje rozdziały i wersety numerycznie, niezależnie od kolejności kluczy JSON;
- tworzy katalog `<KSIĘGA>/<FRAGMENT>/` oraz `Bible.md` i `Commentary.md`;
- wybiera najmniejszy nagłówek Markdown w głównym komentarzu, którego zakres obejmuje cały fragment, albo najmniejszy zestaw sekcji, gdy fragment przekracza ich granicę;
- nie tworzy `5w5.md` i nie interpretuje komentarza;
- odmawia nadpisania istniejących plików bez opcji `--force`.

Użyj `--commentary-alias`, jeśli komentarz stosuje nazwę księgi, której skrypt nie rozpoznaje automatycznie:

```bash
python3 .agents/skills/extract-5w5-sources/scripts/extract_sources.py \
  "2Tm 2,20-26" --commentary-alias "2 Tim"
```

Użyj `--output-root`, aby przeprowadzić bezpieczny test poza docelowym katalogiem. Użyj `--force` wyłącznie po przeczytaniu istniejących plików i potwierdzeniu, że mają zostać zastąpione.

## Granice automatyzacji

Automatyczne dopasowanie działa na zakresach zapisanych w nagłówkach `Commentary.md`. Wydobyta sekcja lub sekcje mogą obejmować więcej wersetów niż żądany fragment, gdy komentarz omawia je wspólnie. Nie uznawaj całego automatycznie wydobytego materiału za gotowy wyciąg końcowy: dokonaj ręcznej selekcji zgodnie z `AGENTS.md`.

Jeśli nie znaleziono sekcji obejmującej fragment, nie zgaduj i nie wybieraj sekcji tylko na podstawie podobnych słów. Sprawdź alias księgi i nagłówki komentarza. Jeśli odpowiedniego materiału rzeczywiście brakuje, zgłoś użytkownikowi konieczność uzupełnienia głównego `Commentary.md`.
