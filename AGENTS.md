# Instrukcje dla agentów

## Cel projektu

Twórz po polsku krótkie opracowania fragmentów Biblii o wysokiej jakości egzegetycznej i teologicznej. Tekst ma informować, objaśniać i prowadzić do odpowiedzi na fragment, a nie przyjmować formy kazania, homilii ani rozbudowanego rozważania dewocyjnego. Docelowa lektura trwa około pięciu minut.

## Twarde reguły

1. `Bible.json` jest jedynym źródłem brzmienia tekstu biblijnego EIB. Cytaty kopiuj znakowo, bez poprawiania, uwspółcześniania ani parafrazy.
2. Egzegezę, kontekst historyczno-literacki, strukturę i główne wnioski teologiczne oprzyj na zweryfikowanym komentarzu z biblioteki Logos. Zapisz potrzebny wyciąg i jego pochodzenie w `Commentary.md` danego fragmentu.
3. Cały `Bible.json` może służyć do kontekstu księgi i powiązań kanonicznych. Wnioski egzegetyczne muszą mieć oparcie w tekście i wykorzystanym komentarzu.
4. Do kwerendy w Logos używaj aplikacji desktopowej zgodnie ze skillem `logos-research`. Użycie źródeł internetowych lub spoza biblioteki Logos wymaga wyraźnego polecenia użytkownika.
5. Jeśli komentarz nie obejmuje fragmentu albo nie wystarcza do rzetelnego wniosku, nie uzupełniaj luki domysłem. Wskaż dokładnie brakujący materiał.
6. Nie nadpisuj istniejącego opracowania ani ręcznych zmian. Najpierw przeczytaj pliki i bieżący diff, potem zmieniaj wyłącznie zakres polecenia.
7. Finalny `5w5.md` celuje w 650–850 słów bez nagłówków. Nie przekraczaj 900 słów bez wyraźnego polecenia użytkownika.

Wspólną normą treści i stylu dla autora oraz recenzenta jest [`tools/styl_5w5.md`](tools/styl_5w5.md). Nie twórz równoległej checklisty.

## Katalog fragmentu

Skrót księgi zawsze ustal na podstawie klucza `.books` albo pola `bsname` w `Bible.json`. Tekst wersetu znajduje się pod ścieżką:

```text
.books[SKRÓT].chapters[ROZDZIAŁ][WERSET]
```

Gotowe opracowanie ma cztery pliki.

```text
<SKRÓT>/
└── <SKRÓT> <ROZDZIAŁ>,<ZAKRES>/
    ├── Bible.md
    ├── Commentary.md
    ├── 5w5.md
    └── 5w5.pdf
```

W nazwie katalogu używaj przecinka i zwykłego łącznika, np. `2Tm 2,20-26` albo `2Tm 1,15-2,7`. Nigdy nie używaj w nazwie dwukropka. Wewnątrz `5w5.md` używaj natomiast dwukropka i półpauzy: `2Tm 2:20–26`, `2Tm 1:15–2:7`.

## Dobór skilli

- Pełne opracowanie albo merytoryczna korekta istniejącego tekstu: użyj `$write-5w5` z `.agents/skills/write-5w5/`.
- Samo wydobycie, odtworzenie lub sprawdzenie źródeł: użyj `$extract-5w5-sources` z `.agents/skills/extract-5w5-sources/`.

## Workflow: trzy fazy

### 1. Źródła

Uruchom ekstraktor najpierw z `--dry-run`. Sprawdź znormalizowany odnośnik i komplet wersetów. Przeczytaj w `Bible.json` fragment z bezpośrednim kontekstem oraz w Logos pełną sekcję komentarza obejmującą fragment. Oceń granice perykopy i wystarczalność materiału, a następnie wydobądź `Bible.md` i zapisz lokalny `Commentary.md`.

Przy kwerendzie możesz też zadać pytania wprost w Study Assistant w aplikacji Logos, zgodnie ze skillem `logos-research`. Podaj dokładny zakres perykopy, ogranicz kwerendę do biblioteki użytkownika i zapytaj np. o tok argumentacji, główne przesłanie lub oczekiwaną reakcję pierwszych odbiorców. Poproś o wskazanie komentarza oraz strony lub sekcji. Wykorzystane wnioski sprawdź w `Bible.json` i w otwartych komentarzach.

Dla nowego opracowania albo polecenia obejmującego źródła skróć lokalny komentarz do materiału potrzebnego dla fragmentu. Zachowaj oryginalne brzmienie, język, nagłówki, kolejność i oznaczenia wersetów; każde cięcie oznacz `[…]`. Przy punktowej korekcie istniejącego `5w5.md` nie zmieniaj lokalnego komentarza, chyba że wykryty błąd źródła jest niezbędny do wykonania tej korekty. Następnie uruchom:

```text
python3 tools/qa_5w5.py "<KSIĘGA>/<FRAGMENT>" --phase sources
```

### 2. Szkielet przed prozą

W docelowej strukturze `5w5.md` ustal najpierw funkcjonalny podział tekstu, jednozdaniowe GMF i ORPS, kotwice kluczowych tez, powiązania kanoniczne, most zastosowania oraz granice pewności. Uruchom bramkę `--phase outline` i niezależny przegląd semantyczny opisany w skillu. Nie rozwijaj prozy, dopóki struktura, GMF i ORPS nie obejmują całego fragmentu. Po akceptacji zachowaj migawkę szkieletu w katalogu tymczasowym poza repozytorium, aby końcowy przegląd mógł wykryć dryf.

### 3. Redakcja i QA

Rozwiń szkielet sekcja po sekcji według wspólnego standardu i przygotuj tabelaryczny `5w5.pdf` z treści `5w5.md`. Uruchom bramkę `--phase final`, wykonaj przegląd dryfu wobec zapisanej migawki i źródeł, wprowadź uzasadnione poprawki w obu wersjach i ponownie uruchom bramkę. Na końcu przeczytaj cały Markdown jednym ciągiem i sprawdź wyrenderowaną stronę PDF. Powracający problem strukturalny po dwóch rundach przeglądu oznacza powrót do fazy 2.

## Pliki źródłowe fragmentu

`Bible.md` zawiera nagłówek z pełnym odnośnikiem, informację „EIB, przekład dosłowny” oraz wszystkie wersety z wyraźnymi numerami, w dokładnym brzmieniu i kolejności z `Bible.json`. Nie zawiera komentarzy ani objaśnień.

`Commentary.md` zaczyna się od zakresu fragmentu i danych źródłowych w osobnym bloku.

```markdown
# Wyciąg z komentarza — <ZAKRES>

> Źródło — <autor, tytuł, wydanie, strony lub sekcja, adres zasobu w Logos>.
> Pominięcia oznaczono `[…]`.
```

Po bloku źródłowym umieść materiał potrzebny do opracowania, np. z sekcji `Form/Structure/Setting`, `Comment` i `Explanation`. Znacznik pominięcia umieść w osobnym wierszu. Archiwalny wyciąg może wskazywać wersję repozytorium i sekcję zachowanego eksportu.

## Obowiązkowa postać `5w5.md`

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

## Postać `5w5.pdf`

Przygotuj jednostronicowy konspekt A4 do prezentacji trwającej 3–5 minut. Użyj [szablonu Typst](tools/5w5.typ). Tabela ma dwie kolumny i sześć wierszy tematycznych. Główne przesłanie i oczekiwana reakcja pierwszych odbiorców mają osobne wiersze. Zasady skracania i kontroli opisują [standard 5w5](tools/styl_5w5.md) oraz [skill autora](.agents/skills/write-5w5/SKILL.md).

## Granica automatyzacji

`tools/qa_5w5.py` sprawdza format, nazwy, dokładność `Bible.md`, obecność metryki wyciągu, pięć części Markdown, odnośniki i objętość oraz obecność pliku z nagłówkiem PDF. Opcja `--commentary` sprawdza również dosłowność wyciągu wobec wskazanego eksportu Markdown. Poprawność teologiczną, wierność wyciągu wobec Logos i wygląd PDF ocenia się odrębnie.

Przed oddaniem przeprowadź samokontrolę i niezależną recenzję dokładnie według sekcji 6–7 `tools/styl_5w5.md`; nie twórz drugiej listy kryteriów.
