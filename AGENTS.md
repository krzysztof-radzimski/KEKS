# Instrukcje dla agentów

## Cel projektu

W projekcie KEKS twórz po polsku opracowania fragmentów Biblii i kazania ekspozycyjne o wysokiej jakości egzegetycznej i teologicznej. Dobierz tryb do zlecenia.

- **Pięciominutówka 5w5.** Zwięzłe opracowanie objaśnia fragment i prowadzi do odpowiedzi. Ma formę studium do przeczytania w około pięć minut. Użyj [`$write-5w5`](.agents/skills/write-5w5/SKILL.md).
- **Kazanie ekspozycyjne KEKS.** Tekst do wygłoszenia prowadzi słuchacza tokiem perykopy od czytania przez objaśnienie tekstu do odpowiedzi. Do szkieletu, pełnego kazania lub jego recenzji użyj [`$write-sermon`](.agents/skills/write-sermon/SKILL.md).
- **Same źródła.** Do wydobycia lub sprawdzenia tekstu i wyciągu użyj [`$extract-5w5-sources`](.agents/skills/extract-5w5-sources/SKILL.md). Ekstraktor zapisuje domyślnie w katalogu `5w5`. Dla kazania wybierz katalog wyjściowy `kazania`.

## Reguły wspólne

1. `Bible.json` jest jedynym źródłem brzmienia tekstu biblijnego EIB. Cytaty kopiuj znakowo, bez poprawiania, uwspółcześniania ani parafrazy.
2. Egzegezę, kontekst historyczno-literacki, strukturę i główne wnioski teologiczne oprzyj na kilku zweryfikowanych komentarzach z biblioteki Logos, a nie na jednym opracowaniu. Pierwszeństwo mają serie, którym użytkownik nadał priorytet w Logos (Library → Prioritize Books). W Passage Guide, w sekcji Commentaries na karcie Priority, weź od góry co najmniej trzy komentarze obejmujące fragment, jeśli biblioteka je zawiera. Komentarz spoza tych serii może je uzupełnić, ale ich nie zastępuje. Zapisz potrzebne wyciągi i ich pochodzenie w `Commentary.md` danego fragmentu.
3. Cały `Bible.json` może służyć do kontekstu księgi i powiązań kanonicznych. Wnioski egzegetyczne muszą mieć oparcie w tekście i wykorzystanych komentarzach. Gdy komentarze się różnią, zapisz ich stanowiska i rację wybranego odczytania.
4. Do kwerendy w Logos używaj aplikacji desktopowej zgodnie ze skillem `logos-research`. Pytania trudne lub sporne kieruj do Study Assistant w trybie Research, opisanego niżej. Użycie źródeł internetowych lub spoza biblioteki Logos wymaga wyraźnego polecenia użytkownika.
5. Jeśli komentarze nie obejmują fragmentu albo nie wystarczają do rzetelnego wniosku, nie uzupełniaj luki domysłem. Wskaż dokładnie brakujący materiał.
6. Nie nadpisuj istniejącego opracowania ani ręcznych zmian. Najpierw przeczytaj pliki i bieżący diff, potem zmieniaj wyłącznie zakres polecenia.

Skrót księgi zawsze ustal na podstawie klucza `.books` albo pola `bsname` w `Bible.json`. Tekst wersetu znajduje się pod ścieżką

```text
.books[SKRÓT].chapters[ROZDZIAŁ][WERSET]
```

Nazwy katalogów używają przecinka i zwykłego łącznika, np. `2Tm 2,20-26` albo `2Tm 1,15-2,7`. W odnośnikach w prozie używaj dwukropka i półpauzy, np. `2Tm 2:20–26`.

### Pliki źródłowe fragmentu

`Bible.md` zawiera wyłącznie nagłówek z odnośnikiem, informację „EIB, przekład dosłowny” oraz wszystkie wersety z wyraźnymi numerami, w dokładnym brzmieniu i kolejności z `Bible.json`. Przy zakresie obejmującym kilka rozdziałów zachowaj ich nagłówki.

`Commentary.md` zaczyna się od zakresu fragmentu i danych źródłowych w osobnym bloku. Każdy wykorzystany komentarz ma w nim własny wiersz `Źródło`, w kolejności priorytetów.

```markdown
# Wyciąg z komentarza — <ZAKRES>

> Źródło — <autor, tytuł, seria i tom, wydawca i rok, strony lub sekcja, adres zasobu w Logos>.
> Źródło — <kolejny komentarz w tym samym układzie>.
> Pominięcia oznaczono `[…]`.
```

Wyciąg z każdego komentarza poprzedź nagłówkiem `## <autor>, <tytuł> (<seria>)`. Zachowaj tekst części potrzebnych do opracowania, np. z sekcji `Form/Structure/Setting`, `Comment` i `Explanation`. Wstaw znacznik pominięcia w osobnym wierszu. Archiwalny wyciąg może wskazywać wersję repozytorium i sekcję zachowanego eksportu.

Trudne pytania zadawaj w Study Assistant w trybie Research (`logos4:StudyAssistant;Mode=research`), zgodnie ze skillem `logos-research`. Ten tryb sam planuje kwerendę, czyta Biblię, słowniki i komentarze z biblioteki użytkownika i zestawia stanowiska. Nadaje się do sporów interpretacyjnych, wariantów tekstu oraz pytań o tok argumentacji, główne przesłanie i oczekiwaną reakcję pierwszych odbiorców. Podaj dokładny zakres perykopy, wymień komentarze z priorytetowych serii i poproś przy każdym stanowisku o komentarz oraz stronę lub sekcję. Zadaj kilka przemyślanych pytań, bo tryb zużywa miesięczny limit AI. Odpowiedź asystenta jest tropem, a nie źródłem. Wykorzystane wnioski sprawdź w `Bible.json` i w otwartych komentarzach, a do `Commentary.md` przenieś tekst komentarza. Pytania, tryb i link do rozmowy zapisz w szkielecie albo w notatkach roboczych.

## Opracowania 5w5

Wspólną normą treści i stylu dla autora oraz recenzenta jest [`tools/styl_5w5.md`](tools/styl_5w5.md). Finalny `5w5.md` celuje w 650–850 słów bez nagłówków. Przekroczenie 900 słów wymaga wyraźnego polecenia użytkownika.

Użytkownik ustalił zasady części opracowania. Obowiązują w `5w5.md`, PDF i DOCX, a szczegóły opisuje sekcja 3 standardu.

- Kontekst nie ogranicza się do tego, co bezpośrednio poprzedza perykopę i po niej następuje. Zaczyna się od bardzo zwięzłego, prosto ujętego kontekstu całej księgi: kto i kiedy ją spisał, dla kogo, kto jest jej pierwszym odbiorcą i jaki ma ton.
- Każdy element Struktury to zakres wersetów i jedno zdanie, które ujmuje sens tej części. Podmiotem zdania jest ten, kto w tej części mówi albo działa. To nie jest streszczenie.
- Główne przesłanie wynika ze Struktury i jednym dobrym zdaniem podaje sens całego fragmentu. Jest swoiste: po samym zdaniu, bez odnośnika, wiadomo, o który fragment Pisma chodzi.
- Teologia biblijna to punkty „**Księga rozdział:wersety** — myśl teologii biblijnej w jednym zdaniu”, np. **Rdz 22:16–17**, ułożone w kolejności ksiąg biblijnych.
- Zastosowanie to jasne pytania konfrontujące, bez nakreślania kontekstu, bo odbiorca zna go już z wcześniejszych części. Każda sprawa ma osobny punkt.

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

Uruchom ekstraktor najpierw z `--dry-run`. Sprawdź znormalizowany odnośnik i komplet wersetów. Przeczytaj w `Bible.json` fragment z bezpośrednim kontekstem oraz w Logos pełne sekcje komentarzy obejmujące fragment, wybranych według reguły 2. Oceń granice perykopy i wystarczalność materiału, a następnie wydobądź `Bible.md` i zapisz lokalny `Commentary.md`.

Dla nowego opracowania albo polecenia obejmującego źródła skróć lokalne wyciągi do materiału potrzebnego dla fragmentu. Zachowaj oryginalne brzmienie, język, nagłówki, kolejność i oznaczenia wersetów; każde cięcie oznacz `[…]`. Przy punktowej korekcie istniejącego `5w5.md` nie zmieniaj lokalnego wyciągu, chyba że wykryty błąd źródła jest niezbędny do wykonania tej korekty. Następnie uruchom:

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

### Postać DOCX

Limit jednej strony dotyczy tylko `5w5.pdf`. Konspekt 5w5 zamówiony jako DOCX nie musi mieścić się na jednej stronie. Nie skracaj zatwierdzonej treści i nie zmniejszaj pisma, odstępów ani marginesów tylko po to, żeby go zmieścić.

### Granica automatyzacji 5w5

`tools/qa_5w5.py` sprawdza format, nazwy, dokładność `Bible.md`, obecność metryki wyciągu, pięć części Markdown, odnośniki i objętość oraz obecność pliku z nagłówkiem PDF. Opcja `--commentary` sprawdza również dosłowność wyciągu wobec wskazanego eksportu Markdown. Poprawność teologiczną, wierność wyciągu wobec Logos i wygląd PDF ocenia się odrębnie.

Przed oddaniem przeprowadź samokontrolę i niezależną recenzję dokładnie według sekcji 6–7 `tools/styl_5w5.md`; nie twórz drugiej listy kryteriów.

## Kazania ekspozycyjne KEKS

Stosuj [standard KEKS](tools/keks_zasady.md) oraz [procedurę kazania](.agents/skills/write-sermon/SKILL.md). Pełny przebieg prowadzi od źródeł przez szkielet i recenzję R0 do rękopisu oraz przeglądu zgodności ze szkieletem.

Kazanie objaśnia słuchaczom tekst Pisma, a nie referuje literatury. Nie jest wykładem ani midraszem. W `Kazanie.md` nie wymieniaj komentatorów ani tytułów komentarzy, nie powołuj się na „komentatorów” i nie nazywaj kazania wykładem. Wniosek z komentarzy podaj jako objaśnienie tekstu, a jego źródło zostaw w `szkielet.md` i `Commentary.md`. Kazanie ma powagę tekstu i mówi do dorosłych. Wstęp od pierwszego zdania wprowadza w sprawę perykopy i pytaniami budzi głód tekstu, zamiast streszczać kazanie. Proza nie brzmi jak pogadanka. Nie zawiera zapowiedzi, etykiet nad własnymi zdaniami ani pytań z gotową odpowiedzią. Szczegóły opisuje sekcja 3 standardu KEKS.

W `kazania/<SKRÓT>/<SKRÓT rozdział,zakres>/` zapisz `Bible.md`, `Commentary.md`, `szkielet.md` i `Kazanie.md` zgodnie z zamówionym etapem. Ten sam fragment może mieć również własny katalog opracowania w `5w5/<SKRÓT>/`.

`tools/qa_sermon.py` prowadzi kontrolę mechaniczną faz `sources`, `outline` i `final`. W fazie `final` zgłasza błąd, gdy proza kazania wymienia autora z preambuły `Commentary.md`. Ostrzega przed słowami „komentator”, „komentarz”, „egzegeta” i „wykład” (SER005). Ostrzega też przed formułką na otwarcie, zapowiedziami, etykietami nad własnymi zdaniami i pytaniami z gotową odpowiedzią (SER006). Teologię, wierność objaśnienia i dopasowanie zastosowania ocenia recenzja według standardu KEKS.
