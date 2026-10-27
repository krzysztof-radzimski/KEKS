---
name: write-5w5
description: "Tworzy lub dopracowuje kompletne polskie opracowanie 5w5 wskazanego fragmentu Biblii w trzech fazach: źródła, sprawdzony szkielet interpretacyjny oraz finalna redakcja z QA. Używaj, gdy użytkownik prosi o przygotowanie 5w5, wykonanie całego workflow fragmentu albo merytoryczną korektę istniejącego 5w5.md. Nie używaj do samego wydobycia Bible.md i Commentary.md bez opracowania."
---

# Tworzenie opracowania 5w5

Pracuj z katalogu głównego projektu. Przeczytaj w całości `AGENTS.md` i `tools/styl_5w5.md`. Wynikiem pozostają dokładnie trzy pliki fragmentu: `Bible.md`, `Commentary.md` i `5w5.md`.

Jeśli katalog lub `5w5.md` już istnieje, najpierw przeczytaj jego zawartość oraz bieżący diff. Nie zastępuj ręcznych zmian użytkownika szkieletem ani wygenerowaną wersją; zmień tylko zakres objęty poleceniem.

Ustal tryb przed pracą: **nowe opracowanie** nie ma jeszcze `5w5.md`; **korekta istniejącego opracowania** zachowuje bieżący plik, a plan zmiany powstaje poza repozytorium. Każda bramka mechaniczna przechodzi dopiero z kodem wyjścia 0. Każde ostrzeżenie trzeba rozstrzygnąć: poprawić przyczynę albo zapisać w notatkach roboczych, dlaczego nie oznacza błędu. W fazach 2–3 dodatkowo wymagany jest semantyczny `WERDYKT: PRZESZEDŁ`. Opisana niżej kontrola bazowa istniejącego pliku jest pomiarem diagnostycznym przed edycją, a nie bramką.

## Faza 1: źródła

1. Użyj `$extract-5w5-sources` najpierw z `--dry-run`, aby ustalić znormalizowany zakres oraz dokładne linie komentarza bez zapisu.
2. Przed wygenerowaniem plików przeczytaj fragment z bezpośrednim kontekstem w `Bible.json` oraz całą wskazaną sekcję głównego `Commentary.md`, także jej strukturę i podsumowanie. Oceń, czy granice perykopy oraz materiał komentarza rzeczywiście obejmują cały żądany fragment.
3. Dla nowego katalogu dopiero po tej ocenie uruchom ekstraktor bez `--dry-run` i bez `--force`. Dla istniejącego katalogu nie generuj źródeł ponownie: przeczytaj je, zwaliduj i zachowaj ręczne zmiany; `--force` wolno użyć tylko na wyraźne polecenie zastąpienia źródeł.
4. Dla nowego opracowania albo polecenia obejmującego źródła skróć lokalny `Commentary.md` do adekwatnego wyciągu. Zachowaj dosłowne brzmienie, kolejność, nagłówki i `[…]` w miejscach cięć. Przy punktowej korekcie istniejącego `5w5.md` nie zmieniaj lokalnego komentarza, chyba że bramka wykazała błąd źródła niezbędny do wykonania tej korekty.
5. Uruchom:

   ```bash
   python3 tools/qa_5w5.py "<KSIĘGA>/<FRAGMENT>" --phase sources
   ```

   Jeśli wydobycie wymagało `--commentary-alias`, przekaż tę samą opcję każdej bramce.

6. W trybie korekty uruchom dodatkowo `--phase final` na nienaruszonym `5w5.md` i zapisz pełny wynik jako stan bazowy. Kod 1 jest tu dopuszczalny wyłącznie dlatego, że to diagnoza zastanego pliku. Jeśli wykryty twardy błąd leży poza zakresem polecenia, nie rozszerzaj samodzielnie zmian: przed edycją uzyskaj decyzję użytkownika, czy zakres obejmuje także ten błąd. Bez rozszerzenia zakresu zatrzymaj pełny workflow i zgłoś, że końcowa bramka nie może osiągnąć kodu 0; nie przedstawiaj częściowej korekty jako ukończonego QA.

Nie przechodź dalej bez kodu 0 bramki źródłowej, rozstrzygnięcia jej ostrzeżeń, wymaganej decyzji o konflikcie zakresu ani wtedy, gdy komentarz nie wystarcza do rzetelnej interpretacji.

## Faza 2: szkielet przed prozą

Utwórz bezpieczny katalog roboczy przez `mktemp -d` i znormalizuj jego ścieżkę oraz ścieżkę korzenia repozytorium. Przed zapisem sprawdź, że katalog istnieje, leży poza repozytorium oraz że żadna z tych dwóch ścieżek nie jest rodzicem drugiej. Zapamiętaj dokładną ścieżkę; nie używaj globu ani szerokiej ścieżki przy późniejszym sprzątaniu.

Dla nowego opracowania zapisz zwięzły szkielet bezpośrednio w docelowym `5w5.md`. Dla korekty istniejącego opracowania najpierw skopiuj bieżący `5w5.md` do bezpiecznego katalogu jako migawkę bazową, pozostaw plik docelowy bez zmian i zapisz kompletny proponowany szkielet po korekcie w osobnym pliku tymczasowym, np. `<TEMP>/outline.md`. W obu trybach szkielet obejmuje kontekst, funkcjonalny podział tekstu, GMF, ORPS, powiązania kanoniczne, most zastosowania, kotwice kluczowych tez oraz nierozstrzygnięte niejasności według `tools/styl_5w5.md`, sekcja 2.

Uruchom bramkę mechaniczną:

```bash
# nowe opracowanie
python3 tools/qa_5w5.py "<KSIĘGA>/<FRAGMENT>" --phase outline

# korekta istniejącego opracowania
python3 tools/qa_5w5.py "<KSIĘGA>/<FRAGMENT>" --phase outline \
  --document "<TEMP>/outline.md"
```

W trybie korekty opcja `--document` sprawdza mechanicznie kompletny plan tymczasowy, więc istniejący twardy błąd w nienaruszonym pliku docelowym nie blokuje zatwierdzenia jego poprawki. Następnie, w obu trybach, zleć recenzentowi wyłącznie odczytową ocenę dokładnie tego samego szkieletu wobec `Bible.md`, lokalnego `Commentary.md`, odpowiedniej pełnej sekcji głównego komentarza i `tools/styl_5w5.md`. Gdy nie ma drugiego agenta, wykonaj oddzielny przebieg recenzji. Stosuj dokładnie protokół, pytania, kody i werdykt z sekcji 7 wspólnego standardu; raport ma najwyżej 10 pozycji.

Nie pisz ani nie zmieniaj prozy, dopóki szkielet nie obejmuje całego fragmentu, GMF i ORPS nie wynikają ze struktury, a recenzent nie zwróci `WERDYKT: PRZESZEDŁ`. Po dwóch nieudanych korektach wróć do źródeł zamiast dopisywać kolejną rundę uwag.

Po werdykcie `PRZESZEDŁ` zachowaj zatwierdzony szkielet w przygotowanym katalogu roboczym. Nie twórz `Plan.md` ani czwartego pliku w katalogu fragmentu. Migawka jest materiałem porównawczym fazy 3, a nie artefaktem projektu.

## Faza 3: redakcja i QA

1. Dla nowego opracowania rozwiń szkielet sekcja po sekcji do 650–850 słów bez nagłówków. Dla korekty istniejącego tekstu nanieś na bieżący plik wyłącznie zmiany zatwierdzone w planie, nie zastępując pozostałej prozy. Po każdej zmienianej części wykonaj trzy pytania samokontroli z `tools/styl_5w5.md`, sekcja 6.
2. Usuń robocze kotwice i notatki, pozostawiając dokładnie pięć wymaganych części oraz jednozdaniowe GMF i ORPS.
3. Uruchom:

   ```bash
   python3 tools/qa_5w5.py "<KSIĘGA>/<FRAGMENT>" --phase final
   ```

   Opcji `--allow-long` użyj tylko wtedy, gdy użytkownik wyraźnie pozwolił przekroczyć 900 słów.
4. Wykonaj niezależny przegląd dryfu: porównaj gotowy tekst z zapisaną migawką sprawdzonego szkieletu i źródłami, a przy korekcie także z migawką bazową. Każdą tezę, której nie było w szkielecie, powiąż z konkretną kotwicą albo zgłoś jako `BRAK-KOTWICY`. Użyj protokołu i kodów z sekcji 7 standardu; dodatkowy kod tej fazy to `DRYF-GMF`. Limit wynosi 12 pozycji; nie wymyślaj uwag dla jego wypełnienia.
5. Przy `WERDYKT: WYMAGA POPRAWEK` wprowadź uzasadnione korekty, ponownie uruchom bramkę finalną i ponów przegląd semantyczny. Faza kończy się dopiero po kodzie 0, rozstrzygnięciu ostrzeżeń i `WERDYKT: PRZESZEDŁ`. Jeśli po dwóch przebiegach wracają problemy strukturalne, wróć do fazy 2.
6. Przeczytaj cały finalny `5w5.md` jednym ciągiem, sprawdzając spójność argumentu, powtórzenia i naturalność polszczyzny, a nie tylko miejsca ostatnio poprawiane.
7. Po zakończeniu albo wcześniejszym przerwaniu pracy usuń wyłącznie zweryfikowany, dokładny katalog tymczasowy utworzony dla tego przebiegu. Jeśli jego ścieżka nie przechodzi ponownej kontroli bezpieczeństwa, pozostaw go i wskaż w raporcie zamiast ryzykować usunięcie niewłaściwego katalogu.

## Granice automatyzacji

Kod wyjścia 0 z `qa_5w5.py` potwierdza format i wierność mechanicznie sprawdzalnych źródeł, nie poprawność teologiczną. Zawsze rozstrzygnij pozycje `OSTRZEŻENIE`, wykonaj wskazane pozycje `RECENZJA` i uzyskaj wymagany werdykt semantyczny. Nie korzystaj z internetu ani dodatkowych komentarzy bez wyraźnego polecenia użytkownika.

## Raport końcowy

Podaj utworzone albo zmienione pliki, wynik trzech bramek, liczbę słów i najważniejsze rozstrzygnięcie interpretacyjne. Wskaż wprost każdą kwestię, której źródła nie pozwoliły rozstrzygnąć.
