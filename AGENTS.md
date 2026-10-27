# Instrukcje dla agentów

## Cel projektu

Twórz po polsku krótkie opracowania fragmentów Biblii o wysokiej jakości egzegetycznej i teologicznej. Tekst ma informować, objaśniać i prowadzić do odpowiedzi na fragment, a nie przyjmować formy kazania, homilii ani rozbudowanego rozważania dewocyjnego. Docelowa lektura trwa około pięciu minut.

## Twarde reguły

1. `Bible.json` jest jedynym źródłem brzmienia tekstu biblijnego EIB. Cytaty kopiuj znakowo, bez poprawiania, uwspółcześniania ani parafrazy.
2. Główny `Commentary.md` jest źródłem prawdy dla egzegezy, kontekstu historyczno-literackiego, struktury i głównych wniosków teologicznych.
3. Cały `Bible.json` może służyć do kontekstu księgi i powiązań kanonicznych, ale wniosek nie może przeczyć analizie głównego komentarza.
4. Nie korzystaj z internetu ani dodatkowych komentarzy bez wyraźnego polecenia użytkownika. Dodatkowe źródło nie zastępuje źródeł projektu ani nie koryguje ich po cichu.
5. Jeśli komentarz nie obejmuje fragmentu albo nie wystarcza do rzetelnego wniosku, nie uzupełniaj luki domysłem. Wskaż dokładnie brakujący materiał.
6. Nie nadpisuj istniejącego opracowania ani ręcznych zmian. Najpierw przeczytaj pliki i bieżący diff, potem zmieniaj wyłącznie zakres polecenia.
7. Finalny `5w5.md` celuje w 650–850 słów bez nagłówków. Nie przekraczaj 900 słów bez wyraźnego polecenia użytkownika.

Wspólną normą treści i stylu dla autora oraz recenzenta jest [`tools/styl_5w5.md`](tools/styl_5w5.md). Nie twórz równoległej checklisty.

## Katalog fragmentu

Skrót księgi zawsze ustal na podstawie klucza `.books` albo pola `bsname` w `Bible.json`. Tekst wersetu znajduje się pod ścieżką:

```text
.books[SKRÓT].chapters[ROZDZIAŁ][WERSET]
```

Każde opracowanie ma dokładnie trzy pliki:

```text
<SKRÓT>/
└── <SKRÓT> <ROZDZIAŁ>,<ZAKRES>/
    ├── Bible.md
    ├── Commentary.md
    └── 5w5.md
```

W nazwie katalogu używaj przecinka i zwykłego łącznika, np. `2Tm 2,20-26` albo `2Tm 1,15-2,7`. Nigdy nie używaj w nazwie dwukropka. Wewnątrz `5w5.md` używaj natomiast dwukropka i półpauzy: `2Tm 2:20–26`, `2Tm 1:15–2:7`.

## Dobór skilli

- Pełne opracowanie albo merytoryczna korekta istniejącego tekstu: użyj `$write-5w5` z `.agents/skills/write-5w5/`.
- Samo wydobycie, odtworzenie lub sprawdzenie źródeł: użyj `$extract-5w5-sources` z `.agents/skills/extract-5w5-sources/`.

## Workflow: trzy fazy

### 1. Źródła

Uruchom ekstraktor najpierw z `--dry-run`. Sprawdź znormalizowany odnośnik i komplet wersetów, po czym przeczytaj fragment z bezpośrednim kontekstem oraz cały wskazany zakres linii głównego komentarza. Oceń granice perykopy i wystarczalność materiału; dopiero potem pozwól ekstraktorowi utworzyć `Bible.md` i roboczy `Commentary.md`.

Dla nowego opracowania albo polecenia obejmującego źródła skróć lokalny komentarz do materiału potrzebnego dla fragmentu. Zachowaj oryginalne brzmienie, język, nagłówki, kolejność i oznaczenia wersetów; każde cięcie oznacz `[…]`. Przy punktowej korekcie istniejącego `5w5.md` nie zmieniaj lokalnego komentarza, chyba że wykryty błąd źródła jest niezbędny do wykonania tej korekty. Następnie uruchom:

```text
python3 tools/qa_5w5.py "<KSIĘGA>/<FRAGMENT>" --phase sources
```

### 2. Szkielet przed prozą

W docelowej strukturze `5w5.md` ustal najpierw funkcjonalny podział tekstu, jednozdaniowe GMF i ORPS, kotwice kluczowych tez, powiązania kanoniczne, most zastosowania oraz granice pewności. Uruchom bramkę `--phase outline` i niezależny przegląd semantyczny opisany w skillu. Nie rozwijaj prozy, dopóki struktura, GMF i ORPS nie obejmują całego fragmentu. Po akceptacji zachowaj migawkę szkieletu w katalogu tymczasowym poza repozytorium, aby końcowy przegląd mógł wykryć dryf bez dodawania czwartego pliku do fragmentu.

### 3. Redakcja i QA

Rozwiń szkielet sekcja po sekcji według wspólnego standardu. Uruchom bramkę `--phase final`, wykonaj przegląd dryfu wobec zapisanej migawki i źródeł, wprowadź uzasadnione poprawki i ponownie uruchom bramkę. Na końcu przeczytaj cały dokument jednym ciągiem. Najwyżej dwie rundy tego samego przeglądu; powracający problem strukturalny oznacza powrót do fazy 2.

## Pliki źródłowe fragmentu

`Bible.md` zawiera nagłówek z pełnym odnośnikiem, informację „EIB, przekład dosłowny” oraz wszystkie wersety z wyraźnymi numerami, w dokładnym brzmieniu i kolejności z `Bible.json`. Nie zawiera komentarzy ani objaśnień.

`Commentary.md` zaczyna się od zakresu fragmentu i ustandaryzowanej informacji:

```markdown
> Wyciąg z głównego `Commentary.md` dotyczący <ZAKRES>. Pominięcia oznaczono `[…]`.
```

Automatyczna preambuła ekstraktora pozostaje dozwolona przed ręcznym ograniczeniem materiału. Plik zawiera adekwatny materiał z sekcji takich jak `Form/Structure/Setting`, `Comment` i `Explanation`, lecz nie przedstawia pominięć jako pełnej treści źródła.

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

## Granica automatyzacji

`tools/qa_5w5.py` potwierdza format, nazwy, dokładność `Bible.md`, dosłowność zachowanych fragmentów komentarza, obecność pięciu części, zapis odnośników i objętość. Kod 0 nie potwierdza poprawności teologicznej.

Przed oddaniem przeprowadź samokontrolę i niezależną recenzję dokładnie według sekcji 6–7 `tools/styl_5w5.md`; nie twórz drugiej listy kryteriów.
