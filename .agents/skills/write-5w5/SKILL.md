---
name: write-5w5
description: "Tworzy lub dopracowuje polskie opracowanie fragmentu Biblii w Markdown i tabelaryczny plan prezentacji w PDF. Prowadzi przez źródła w Bible.json i Logos, sprawdzony szkielet i finalną redakcję z QA. Używaj do pełnego 5w5, korekty merytorycznej lub przygotowania konspektu PDF z gotowego 5w5.md."
---

# Tworzenie opracowania 5w5

Pracuj z katalogu głównego projektu. Przeczytaj w całości `AGENTS.md` i `tools/styl_5w5.md`. Zapisz komplet w katalogu `5w5/<SKRÓT>/<SKRÓT rozdział,zakres>/` w czterech plikach `Bible.md`, `Commentary.md`, `5w5.md` i `5w5.pdf`. Gdy zamówiono tylko konspekt PDF z gotowego Markdown, zastosuj etap „Konspekt PDF” i porównaj oba dokumenty.

Jeśli katalog lub `5w5.md` już istnieje, najpierw przeczytaj jego zawartość oraz bieżący diff. Nie zastępuj ręcznych zmian użytkownika szkieletem ani wygenerowaną wersją; zmień tylko zakres objęty poleceniem.

Ustal tryb przed pracą: **nowe opracowanie** nie ma jeszcze `5w5.md`; **korekta istniejącego opracowania** zachowuje bieżący plik, a plan zmiany powstaje poza repozytorium. Każda bramka mechaniczna przechodzi dopiero z kodem wyjścia 0. Każde ostrzeżenie trzeba rozstrzygnąć: poprawić przyczynę albo zapisać w notatkach roboczych, dlaczego nie oznacza błędu. W fazach 2–3 dodatkowo wymagany jest semantyczny `WERDYKT: PRZESZEDŁ`. Opisana niżej kontrola bazowa istniejącego pliku jest pomiarem diagnostycznym przed edycją, a nie bramką.

## Faza 1: źródła

1. Użyj `$extract-5w5-sources` najpierw z `--dry-run`, aby ustalić znormalizowany zakres bez zapisu.
2. Przeczytaj fragment z bezpośrednim kontekstem w `Bible.json` oraz całe sekcje kilku komentarzy w Logos, w tym ich strukturę i podsumowanie. Komentarze wybierz według reguły 2 w `AGENTS.md`: w Passage Guide, na karcie Priority, weź od góry co najmniej trzy obejmujące fragment, jeśli biblioteka je zawiera. Pytania trudne lub sporne zadaj w Study Assistant w trybie Research i sprawdź jego tropy w tych komentarzach. Z tych samych komentarzy wyeksportuj części wstępu o autorze, czasie powstania, adresatach i celu księgi, bo Kontekst zaczyna się od kontekstu całej księgi (`tools/styl_5w5.md`, sekcja 3). Oceń granice perykopy i wystarczalność materiału.
3. Dla nowego opracowania wydobądź `Bible.md`, a w `Commentary.md` zapisz wyciągi z Logos z metryką każdego źródła według `AGENTS.md`. Gdy źródła już istnieją, przeczytaj je i zweryfikuj. Przy korekcie punktowej zmień wyciąg tylko wtedy, gdy jest to potrzebne dla zamówionej korekty.
4. Uruchom bramkę źródłową.

   ```bash
   python3 tools/qa_5w5.py "5w5/<KSIĘGA>/<FRAGMENT>" --phase sources
   ```

   Jeśli porównujesz wyciąg z przygotowanym eksportem lokalnym, przekaż do każdej bramki `--commentary "<ścieżka do eksportu>"` i w razie potrzeby ten sam `--commentary-alias`.

5. W trybie korekty uruchom dodatkowo `--phase final` i zapisz pełny wynik jako stan bazowy. Kod 1 jest tu dopuszczalny, ponieważ diagnozujesz zastaną wersję. Jeśli twardy błąd wymaga rozszerzenia zakresu polecenia, uzyskaj decyzję użytkownika przed zmianą.

Nie przechodź dalej bez kodu 0 bramki źródłowej, rozstrzygnięcia jej ostrzeżeń, wymaganej decyzji o konflikcie zakresu ani wtedy, gdy komentarze nie wystarczają do rzetelnej interpretacji.

## Faza 2: szkielet przed prozą

Utwórz bezpieczny katalog roboczy przez `mktemp -d` i znormalizuj jego ścieżkę oraz ścieżkę korzenia repozytorium. Przed zapisem sprawdź, że katalog istnieje, leży poza repozytorium oraz że żadna z tych dwóch ścieżek nie jest rodzicem drugiej. Zapamiętaj dokładną ścieżkę; nie używaj globu ani szerokiej ścieżki przy późniejszym sprzątaniu.

Dla nowego opracowania zapisz zwięzły szkielet bezpośrednio w docelowym `5w5.md`. Dla korekty istniejącego opracowania najpierw skopiuj bieżący `5w5.md` do bezpiecznego katalogu jako migawkę bazową, pozostaw plik docelowy bez zmian i zapisz kompletny proponowany szkielet po korekcie w osobnym pliku tymczasowym, np. `<TEMP>/outline.md`. W obu trybach szkielet obejmuje kontekst, funkcjonalny podział tekstu, GMF, ORPS, powiązania kanoniczne, most zastosowania, kotwice kluczowych tez oraz nierozstrzygnięte niejasności według `tools/styl_5w5.md`, sekcja 2.

Uruchom bramkę mechaniczną:

```bash
# nowe opracowanie
python3 tools/qa_5w5.py "5w5/<KSIĘGA>/<FRAGMENT>" --phase outline

# korekta istniejącego opracowania
python3 tools/qa_5w5.py "5w5/<KSIĘGA>/<FRAGMENT>" --phase outline \
  --document "<TEMP>/outline.md"
```

W trybie korekty opcja `--document` sprawdza mechanicznie kompletny plan tymczasowy, więc istniejący twardy błąd w nienaruszonym pliku docelowym nie blokuje zatwierdzenia jego poprawki. Następnie wykonaj test rozpoznawalności GMF z `tools/styl_5w5.md`, sekcja 3. Zakryj odnośnik i porównaj GMF z sąsiednimi perykopami oraz tekstami paralelnymi lub podobnymi tematycznie. Fragmenty użyte do porównania zapisz w notatkach roboczych, bo sekcja 3 szkieletu mieści wyłącznie pola GMF i ORPS. Potem, w obu trybach, zleć recenzentowi wyłącznie odczytową ocenę tego samego szkieletu wobec `Bible.md`, lokalnego `Commentary.md`, pełnych sekcji wykorzystanych komentarzy z Logos i `tools/styl_5w5.md`. Gdy nie ma drugiego agenta, wykonaj oddzielny przebieg recenzji. Stosuj protokół, pytania, kody i werdykt z sekcji 7 wspólnego standardu. Raport ma najwyżej 10 pozycji.

Nie pisz ani nie zmieniaj prozy, dopóki szkielet nie obejmuje całego fragmentu, GMF i ORPS nie wynikają ze struktury, GMF nie przejdzie testu rozpoznawalności, a recenzent nie zwróci `WERDYKT: PRZESZEDŁ`. Po dwóch nieudanych korektach wróć do źródeł zamiast dopisywać kolejną rundę uwag.

Po werdykcie `PRZESZEDŁ` zachowaj zatwierdzony szkielet w przygotowanym katalogu roboczym poza repozytorium. Użyj migawki do porównania w fazie 3.

## Faza 3: redakcja i QA

1. Dla nowego opracowania rozwiń szkielet sekcja po sekcji do 650–850 słów bez nagłówków. Dla korekty istniejącego tekstu nanieś na bieżący plik wyłącznie zmiany zatwierdzone w planie, nie zastępując pozostałej prozy. Po każdej zmienianej części wykonaj trzy pytania samokontroli z `tools/styl_5w5.md`, sekcja 6.
2. Usuń robocze kotwice i notatki, pozostawiając dokładnie pięć wymaganych części oraz jednozdaniowe GMF i ORPS.
3. Na podstawie treści Markdown przygotuj `5w5.pdf` według instrukcji poniżej. Uruchom bramkę finalną.

   ```bash
   python3 tools/qa_5w5.py "5w5/<KSIĘGA>/<FRAGMENT>" --phase final
   ```

   Opcji `--allow-long` użyj tylko wtedy, gdy użytkownik wyraźnie pozwolił przekroczyć 900 słów.
4. Wykonaj niezależny przegląd dryfu: porównaj gotowy tekst z zapisaną migawką sprawdzonego szkieletu i źródłami, a przy korekcie także z migawką bazową. Każdą tezę, której nie było w szkielecie, powiąż z konkretną kotwicą albo zgłoś jako `BRAK-KOTWICY`. Użyj protokołu i kodów z sekcji 7 standardu; dodatkowy kod tej fazy to `DRYF-GMF`. Limit wynosi 12 pozycji; nie wymyślaj uwag dla jego wypełnienia.
5. Przy `WERDYKT: WYMAGA POPRAWEK` wprowadź uzasadnione korekty i uaktualnij PDF, gdy zmieniła się jego treść. Ponów bramkę finalną i przegląd semantyczny. Faza kończy się po kodzie 0, rozstrzygnięciu ostrzeżeń i `WERDYKT: PRZESZEDŁ`. Jeśli po dwóch przebiegach wracają problemy strukturalne, wróć do fazy 2.
6. Przeczytaj cały finalny `5w5.md` jednym ciągiem, sprawdzając spójność argumentu, powtórzenia i naturalność polszczyzny, a nie tylko miejsca ostatnio poprawiane.
7. Po zakończeniu albo wcześniejszym przerwaniu pracy usuń wyłącznie zweryfikowany, dokładny katalog tymczasowy utworzony dla tego przebiegu. Jeśli jego ścieżka nie przechodzi ponownej kontroli bezpieczeństwa, pozostaw go i wskaż w raporcie zamiast ryzykować usunięcie niewłaściwego katalogu.

## Konspekt PDF

Przeczytaj skill PDF pakietu ABC Office przed przygotowaniem pliku. W katalogu roboczym poza repozytorium umieść kopię `tools/5w5.typ` jako `layout.typ` i zapisz `outline.typ` z sześcioma polami wypełnionymi skrótem z Markdown.

```typst
#import "layout.typ": study-outline

#study-outline("2Tm 2:20–26", (
  background: [Punkt o całej księdze (autor, czas, adresaci, ton), potem bliższy kontekst],
  structure: [Zakresy wersetów, przy każdym jedno zdanie: kto w tej części mówi lub działa i z jakim sensem],
  main-point: [Jedno swoiste zdanie z elementów struktury, po którym bez odnośnika rozpoznasz fragment],
  expected-response: [Jednozdaniowa reakcja pierwotnych odbiorców],
  biblical-theology: [Punkty „odnośnik — jedno zdanie” w kolejności ksiąg],
  application: [Jasne pytania konfrontujące bez wstępu, każda sprawa w osobnym punkcie],
))
```

Pierwszy argument to odnośnik w tytule konspektu. Gdy fragment ma utrwaloną nazwę, dopisz ją w nawiasie, np. `#study-outline("Łk 1:67–80 (Benedictus)", …)`. Tak samo zatytułuj konspekt DOCX. W polach opisowych użyj list Typst. Pierwszy punkt Kontekstu prosto i bardzo zwięźle opisuje całą księgę: kto ją napisał, kiedy, do kogo i jakim tonem. Dalsze punkty podają bliższy kontekst przed fragmentem i po nim. W polu struktury wyróżnij zakresy wersetów. Przy każdym zakresie podaj jedno zdanie o sensie części, bez streszczenia i bez cytatów. Podmiotem zdania jest ten, kto w tej części mówi albo działa, a werset wprowadzający mowę lub pieśń należy do części, którą otwiera (`tools/styl_5w5.md`, sekcja 3). Tak samo wypełnij wiersz STRUKTURA w konspekcie DOCX. Główne przesłanie wyprowadź z tych zdań: jedno dobre zdanie o sensie całego fragmentu, które nazywa mówiącego lub działającego i twierdzenie właściwe temu tekstowi, tak że po nim samym rozpoznasz fragment. W Teologii biblijnej każdy punkt zaczyna pogrubiony odnośnik (np. **Rdz 22:16–17**), po nim półpauza i jedno zdanie bez cytatów. Punkty idą w kolejności ksiąg biblijnych, a kolejność sprawdzisz polem `bnumber` w `Bible.json`. Zastosowanie to same jasne pytania konfrontujące, bez zdań wprowadzających kontekst. Każdą sprawę zapisz w osobnym punkcie. Te same zasady obowiązują w konspekcie DOCX. Uruchom poniższe polecenia w katalogu roboczym.

```bash
office="/Applications/code-architect.app/Contents/Resources/backend/plugins/abc-office/scripts/office.mjs"
node "$office" typst outline.typ 5w5.pdf
node "$office" pdf-info 5w5.pdf
node "$office" render 5w5.pdf preview --pages 1
```

Sprawdź, czy dokument ma jedną stronę A4 i wszystkie wiersze są czytelne. Przeczytaj konspekt obok `5w5.md` i sprawdź zachowanie tez, zakresów oraz stopnia pewności. Umieść sprawdzony `5w5.pdf` obok `5w5.md`.

## Granice automatyzacji

Kod wyjścia 0 z `qa_5w5.py` potwierdza przejście kontroli mechanicznej. Zawsze rozstrzygnij pozycje `OSTRZEŻENIE`, wykonaj wskazane pozycje `RECENZJA` i uzyskaj wymagany werdykt semantyczny. Użycie źródeł spoza `Bible.json` i biblioteki Logos wymaga wyraźnego polecenia użytkownika.

## Raport końcowy

Podaj utworzone albo zmienione pliki, wynik trzech bramek, liczbę słów i najważniejsze rozstrzygnięcie interpretacyjne. Wskaż wprost każdą kwestię, której źródła nie pozwoliły rozstrzygnąć.
