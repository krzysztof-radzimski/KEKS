# Instrukcje dla agentów

## Cel projektu

W projekcie KEKS twórz po polsku opracowania fragmentów Biblii i kazania ekspozycyjne o wysokiej jakości egzegetycznej i teologicznej. Dobierz tryb do zlecenia.

- **Pięciominutówka 5w5.** Zwięzłe opracowanie objaśnia fragment i prowadzi do odpowiedzi. Ma formę studium do przeczytania w około pięć minut. Użyj [`$write-5w5`](.agents/skills/write-5w5/SKILL.md).
- **Kazanie ekspozycyjne KEKS.** Tekst do wygłoszenia prowadzi słuchacza tokiem perykopy od czytania przez wykład do odpowiedzi. Do szkieletu, pełnego kazania lub jego recenzji użyj [`$write-sermon`](.agents/skills/write-sermon/SKILL.md).
- **Same źródła.** Do wydobycia lub sprawdzenia tekstu i wyciągu użyj [`$extract-5w5-sources`](.agents/skills/extract-5w5-sources/SKILL.md). Ekstraktor zapisuje domyślnie w katalogu `5w5`. Dla kazania wybierz katalog wyjściowy `kazania`.

## Reguły wspólne

1. `Bible.json` jest jedynym źródłem brzmienia tekstu biblijnego EIB. Cytaty kopiuj znakowo, bez poprawiania, uwspółcześniania ani parafrazy.
2. Egzegezę, kontekst historyczno-literacki, strukturę i główne wnioski teologiczne oprzyj na zweryfikowanym komentarzu z biblioteki Logos. Zapisz potrzebny wyciąg i jego pochodzenie w `Commentary.md` danego fragmentu.
3. Cały `Bible.json` może służyć do kontekstu księgi i powiązań kanonicznych. Wnioski egzegetyczne muszą mieć oparcie w tekście i wykorzystanym komentarzu.
4. Do kwerendy w Logos używaj aplikacji desktopowej zgodnie ze skillem `logos-research`. Użycie źródeł internetowych lub spoza biblioteki Logos wymaga wyraźnego polecenia użytkownika.
5. Jeśli komentarz nie obejmuje fragmentu albo nie wystarcza do rzetelnego wniosku, nie uzupełniaj luki domysłem. Wskaż dokładnie brakujący materiał.
6. Nie nadpisuj istniejącego opracowania ani ręcznych zmian. Najpierw przeczytaj pliki i bieżący diff, potem zmieniaj wyłącznie zakres polecenia.

Skrót księgi zawsze ustal na podstawie klucza `.books` albo pola `bsname` w `Bible.json`. Tekst wersetu znajduje się pod ścieżką

```text
.books[SKRÓT].chapters[ROZDZIAŁ][WERSET]
```

Nazwy katalogów używają przecinka i zwykłego łącznika, np. `2Tm 2,20-26` albo `2Tm 1,15-2,7`. W odnośnikach w prozie używaj dwukropka i półpauzy, np. `2Tm 2:20–26`.

### Pliki źródłowe fragmentu

`Bible.md` zawiera wyłącznie nagłówek z odnośnikiem, informację „EIB, przekład dosłowny” oraz wszystkie wersety z wyraźnymi numerami, w dokładnym brzmieniu i kolejności z `Bible.json`. Przy zakresie obejmującym kilka rozdziałów zachowaj ich nagłówki.

`Commentary.md` zaczyna się od zakresu fragmentu i danych źródłowych w osobnym bloku.

```markdown
# Wyciąg z komentarza — <ZAKRES>

> Źródło — <autor, tytuł, wydanie, strony lub sekcja, adres zasobu w Logos>.
> Pominięcia oznaczono `[…]`.
```

Zachowaj tekst części potrzebnych do opracowania, np. z sekcji `Form/Structure/Setting`, `Comment` i `Explanation`. Wstaw znacznik pominięcia w osobnym wierszu. Archiwalny wyciąg może wskazywać wersję repozytorium i sekcję zachowanego eksportu.

Przy kwerendzie możesz też zadać pytania wprost w Study Assistant w aplikacji Logos, zgodnie ze skillem `logos-research`. Podaj dokładny zakres perykopy, ogranicz kwerendę do biblioteki użytkownika i zapytaj np. o tok argumentacji, główne przesłanie lub oczekiwaną reakcję pierwszych odbiorców. Poproś o wskazanie komentarza oraz strony lub sekcji. Wykorzystane wnioski sprawdź w `Bible.json` i w otwartych komentarzach.

## Opracowania 5w5

Wspólną normą treści i stylu dla autora oraz recenzenta jest [`tools/styl_5w5.md`](tools/styl_5w5.md). Finalny `5w5.md` celuje w 650–850 słów bez nagłówków. Przekroczenie 900 słów wymaga wyraźnego polecenia użytkownika.

Opracowania 5w5 leżą w katalogu `5w5`, w podkatalogu księgi. Gotowe opracowanie ma cztery pliki.

```text
5w5/
└── <SKRÓT>/
    └── <SKRÓT> <ROZDZIAŁ>,<ZAKRES>/
        ├── Bible.md
        ├── Commentary.md
        ├── 5w5.md
        └── 5w5.pdf
```

### 1. Źródła

Uruchom ekstraktor najpierw z `--dry-run`. Sprawdź znormalizowany odnośnik i komplet wersetów. Przeczytaj w `Bible.json` fragment z bezpośrednim kontekstem oraz w Logos pełną sekcję komentarza obejmującą fragment. Oceń granice perykopy i wystarczalność materiału, a następnie wydobądź `Bible.md` i zapisz lokalny `Commentary.md`.

Dla nowego opracowania albo polecenia obejmującego źródła skróć lokalny komentarz do materiału potrzebnego dla fragmentu. Zachowaj oryginalne brzmienie, język, nagłówki, kolejność i oznaczenia wersetów; każde cięcie oznacz `[…]`. Przy punktowej korekcie istniejącego `5w5.md` nie zmieniaj lokalnego komentarza, chyba że wykryty błąd źródła jest niezbędny do wykonania tej korekty. Następnie uruchom:

```text
python3 tools/qa_5w5.py "5w5/<KSIĘGA>/<FRAGMENT>" --phase sources
```

### 2. Szkielet przed prozą

W docelowej strukturze `5w5.md` ustal najpierw funkcjonalny podział tekstu, jednozdaniowe GMF i ORPS, kotwice kluczowych tez, powiązania kanoniczne, most zastosowania oraz granice pewności. Uruchom bramkę `--phase outline` i niezależny przegląd semantyczny opisany w skillu. Nie rozwijaj prozy, dopóki struktura, GMF i ORPS nie obejmują całego fragmentu. Po akceptacji zachowaj migawkę szkieletu w katalogu tymczasowym poza repozytorium, aby końcowy przegląd mógł wykryć dryf.

### 3. Redakcja i QA

Rozwiń szkielet sekcja po sekcji według wspólnego standardu i przygotuj tabelaryczny `5w5.pdf` z treści `5w5.md`. Uruchom bramkę `--phase final`, wykonaj przegląd dryfu wobec zapisanej migawki i źródeł, wprowadź uzasadnione poprawki w obu wersjach i ponownie uruchom bramkę. Na końcu przeczytaj cały Markdown jednym ciągiem i sprawdź wyrenderowaną stronę PDF. Powracający problem strukturalny po dwóch rundach przeglądu oznacza powrót do fazy 2.

### Obowiązkowa postać `5w5.md`

```markdown
# <ODNOŚNIK> — 5w5

## 1. Kontekst

## 2. Struktura

## 3. GMF + ORPS

**GMF:** Jedno pełne zdanie.

**ORPS:** Jedno pełne zdanie o reakcji pierwotnych odbiorców.

## 4. Teologia biblijna

## 5. Zastosowanie
```

Nie dodawaj szóstej części, osobnego wstępu ani zakończenia.

### Postać `5w5.pdf`

Przygotuj jednostronicowy konspekt A4 do prezentacji trwającej 3–5 minut. Użyj [szablonu Typst](tools/5w5.typ). Tabela ma dwie kolumny i sześć wierszy tematycznych. Główne przesłanie i oczekiwana reakcja pierwszych odbiorców mają osobne wiersze. Zasady skracania i kontroli opisują [standard 5w5](tools/styl_5w5.md) oraz [skill autora](.agents/skills/write-5w5/SKILL.md).

### Granica automatyzacji 5w5

`tools/qa_5w5.py` sprawdza format, nazwy, dokładność `Bible.md`, obecność metryki wyciągu, pięć części Markdown, odnośniki i objętość oraz obecność pliku z nagłówkiem PDF. Opcja `--commentary` sprawdza również dosłowność wyciągu wobec wskazanego eksportu Markdown. Poprawność teologiczną, wierność wyciągu wobec Logos i wygląd PDF ocenia się odrębnie.

Przed oddaniem przeprowadź samokontrolę i niezależną recenzję dokładnie według sekcji 6–7 `tools/styl_5w5.md`; nie twórz drugiej listy kryteriów.

## Kazania ekspozycyjne KEKS

Stosuj [standard KEKS](tools/keks_zasady.md) oraz [procedurę kazania](.agents/skills/write-sermon/SKILL.md). Pełny przebieg prowadzi od źródeł przez szkielet i recenzję R0 do rękopisu oraz przeglądu zgodności ze szkieletem.

W `kazania/<SKRÓT>/<SKRÓT rozdział,zakres>/` zapisz `Bible.md`, `Commentary.md`, `szkielet.md` i `Kazanie.md` zgodnie z zamówionym etapem. Ten sam fragment może mieć również własny katalog opracowania w `5w5/<SKRÓT>/`.

`tools/qa_sermon.py` prowadzi kontrolę mechaniczną faz `sources`, `outline` i `final`. Teologię, wierność wykładu i dopasowanie zastosowania ocenia recenzja według standardu KEKS.
