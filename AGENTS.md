# Instrukcje dla agentów

## Cel i trasa

Projekt KEKS tworzy po polsku opracowania fragmentów Biblii i kazania ekspozycyjne o wysokiej jakości egzegetycznej i teologicznej. Każde zlecenie prowadzi jeden skill:

| Zlecenie | Skill | Standard |
| --- | --- | --- |
| Pięciominutówka 5w5, czyli konspekt studium fragmentu albo całej księgi | [`$write-5w5`](.agents/skills/write-5w5/SKILL.md) | [`tools/styl_5w5.md`](tools/styl_5w5.md) |
| Kazanie ekspozycyjne KEKS: nowe, poprawa albo recenzja | [`$write-sermon`](.agents/skills/write-sermon/SKILL.md) | [`tools/keks_zasady.md`](tools/keks_zasady.md) |
| Same źródła fragmentu albo całej księgi: `Bible.md` i `Commentary.md` | [`$extract-5w5-sources`](.agents/skills/extract-5w5-sources/SKILL.md) | Format w skillu |

Przed pisaniem i recenzją przeczytaj [wspólną metodę KEKS](tools/keks_method.md) i standard właściwy dla danego zlecenia. Skill prowadzi przez etapy pracy. Podstawą metody jest [Warsztat kaznodziei](assets/KEKS.pdf), zwłaszcza schemat na ostatniej stronie. Prowadź czytelnika za zamysłem autora biblijnego. Zachowaj jego ton i oczekiwaną przemianę. Układ dokumentu służy prezentacji wyników, nie wyznacza sposobu myślenia.

**5w5 jest zwięzłym źródłem informacji do studium.** W Kontekście i pozostałych pięciu wierszach przedstawiaj fakty z tekstu biblijnego i uzasadnione wnioski. Dodatkowe tło czerp wyłącznie ze sprawdzonych komentarzy w Logos. Unikaj stylu kaznodziejskiego.

## Reguły wspólne

1. `Bible.json` jest jedynym źródłem brzmienia tekstu biblijnego EIB. Cytaty kopiuj znakowo, bez poprawiania, uwspółcześniania ani parafrazy. Tekst wersetu leży pod `.books[SKRÓT].chapters[ROZDZIAŁ][WERSET]`. Skrót księgi bierz z klucza `.books` albo pola `bsname`, pełną nazwę z pola `bname`, a kolejność ksiąg z pola `bnumber`.
2. Najpierw przeczytaj tekst biblijny i zapisz własne obserwacje. Sprawdź egzegezę, kontekst, strukturę i wnioski teologiczne w kilku komentarzach z biblioteki Logos. W Passage Guide, w sekcji Commentaries na karcie Priority, weź od góry co najmniej trzy komentarze obejmujące zakres, jeśli biblioteka je zawiera. Są to serie, którym użytkownik nadał priorytet (Library → Prioritize Books). Przy mniejszej dostępności uwzględnij wszystkie pasujące i udokumentuj ograniczenie zgodnie z `$extract-5w5-sources`. Komentarze pomocnicze nie liczą się do Priority. Gdy komentarze się różnią, zapisz ich stanowiska i rację wybranego odczytania.
3. Logos obsługuj w aplikacji desktopowej według skilla `logos-research`. Pytania trudne lub sporne, np. o warianty tekstu, spory interpretacyjne, tok argumentacji, główne przesłanie i reakcję pierwszych odbiorców, zadawaj w Study Assistant w trybie Research (`logos4:StudyAssistant;Mode=research`). Podaj dokładny zakres, wymień komentarze z priorytetowych serii i proś przy każdym stanowisku o komentarz oraz stronę lub sekcję. Zadaj kilka przemyślanych pytań, bo tryb zużywa miesięczny limit AI. Odpowiedź asystenta jest tropem, a nie źródłem. Sprawdź ją w `Bible.json` i w otwartych komentarzach, a do `Commentary.md` przenieś tekst komentarza. Zapisz pytania, tryb i link do rozmowy.
4. Źródeł internetowych i spoza biblioteki Logos używaj wyłącznie na wyraźne polecenie użytkownika.
5. Gdy komentarze nie obejmują fragmentu albo nie wystarczają do rzetelnego wniosku, nie uzupełniaj luki domysłem. Wskaż dokładnie brakujący materiał.
6. Nie nadpisuj istniejącego opracowania ani ręcznych zmian użytkownika. Najpierw przeczytaj pliki i sprawdź bieżące zmiany (`git status`), potem zmieniaj wyłącznie zakres polecenia.
7. We własnym tekście, także w nagłówkach, metrykach i szkieletach, nie używaj długiej pauzy (U+2014). Gdy potrzebny jest myślnik, użyj półpauzy `–` ze spacjami. W zakresach wersetów pisz półpauzę bez spacji. Zachowaj oryginalną interpunkcję EIB, cytatów i wyciągów z komentarzy.

## Pliki

Katalog fragmentu nazywa się odnośnikiem z przecinkiem i zwykłym łącznikiem, np. `2Tm 2,20-26` albo `2Tm 1,15-2,7`. W treści dokumentów odnośnik ma dwukropek i półpauzę, np. `2Tm 2:20–26`. Katalog 5w5 całej księgi nazywa się samym skrótem księgi, np. `5w5/2Tm/2Tm/` z konspektem `2Tm - 5w5.docx`, a ten skrót jest odnośnikiem opracowania.

```text
5w5/<SKRÓT>/<FRAGMENT>/
├── Bible.md
├── Commentary.md
└── <FRAGMENT> - 5w5.docx
kazania/<SKRÓT>/<FRAGMENT>/
├── szkielet.md
└── <FRAGMENT> - Kazanie.docx
```

`Bible.md` i `Commentary.md` leżą tylko w katalogu 5w5. Kazanie korzysta z nich i nie ma własnych kopii.

## Dokumenty DOCX

Konspekt 5w5 i kazanie oddajesz wyłącznie jako DOCX. Nie twórz ich w Markdown ani w PDF.

1. Nowy dokument powstaje z kopii wzoru z `tools/`. Polecenie kopiowania i program wypełnienia podaje skill. Znaczniki `[[…]]` we wzorze oznaczają miejsca do wypełnienia. Przed kopiowaniem upewnij się, że plik docelowy nie istnieje. Po otwarciu sprawdź ścieżkę i obecność znaczników wzoru. Programu dla nowego dokumentu użyj wyłącznie na właśnie utworzonej kopii. Gdy plik już istniał, zachowaj go i pracuj w trybie korekty tylko w granicach zlecenia.
2. Dokument otwierasz w zakładce „Dokument” (`document_open`) i zmieniasz wyłącznie programami `document_program`. Nie twórz ani nie zmieniaj DOCX skryptami lub narzędziem zapisu plików.
3. Zakładka nie widzi zmian wprowadzonych poza nią, a otwarty w niej dokument zapisuje się po każdym programie i przy otwarciu innego pliku. Przed każdym programem i przed otwarciem innego pliku sprawdź `git status`. Gdy dokument z zakładki zmienił się na dysku bez Twojego udziału, nie zapisuj go i poproś użytkownika o decyzję. Tak samo postąp, gdy edytor pyta, czy nadpisać plik, czy wczytać go z dysku.
4. Nie zmieniaj stylów, pisma, odstępów ani marginesów wzoru. Nie skracaj zatwierdzonej treści, żeby zmieścić dokument na określonej liczbie stron.
5. Wygląd dokumentu sprawdzasz sam w zakładce (`document_view`). Recenzent czyta tekst wyeksportowany przez bramkę.

## Katalog roboczy

Szkielet 5w5, notatki, eksporty i migawki piszesz w Markdown w katalogu utworzonym przez `mktemp -d`, oznaczonym w skillach jako `<TEMP>`. Przed pierwszym zapisem sprawdź, czy ten katalog i repozytorium nie są zagnieżdżone jeden w drugim. To, co ma przetrwać pracę, przenieś do raportu albo do pliku w repozytorium wskazanego przez skill. Na końcu pracy, także przerwanej, ponownie sprawdź ścieżkę i usuń dokładnie ten katalog. Gdy ponowne sprawdzenie nie przejdzie, zostaw katalog i podaj jego ścieżkę w raporcie.

## Kontrola jakości

- Bramki `tools/qa_5w5.py` i `tools/qa_sermon.py` sprawdzają mechanicznie źródła, szkielet i DOCX. Bramka przechodzi przy kodzie wyjścia 0. Każde `OSTRZEŻENIE` usuń albo uzasadnij, a uzasadnienie podaj w raporcie. Pozycje `RECENZJA` sprawdza recenzja.
- Kod 0 nie zastępuje recenzji. Sens, ton, wierność źródłom i zasadność zastosowania ocenia recenzent. Wariant `--archive-review` służy diagnozie dawnych materiałów. Wyniku tego trybu ani porównania z pojedynczym eksportem nie przedstawiaj jako zaliczenia pełnej kontroli nowej pracy. Przy korekcie punktowej odróżnij wynik zmiany od zastanych problemów całego pliku.
- Recenzję zleć drugiemu agentowi, który tylko czyta pliki, nie używa pulpitu ani `ask_user` i zwraca uwagi do sesji głównej. Przekaż mu ścieżki standardu, źródeł i plików z `<TEMP>`. Bez drugiego agenta wykonaj osobny przebieg recenzji i zaznacz to w raporcie. Decyzje użytkownika zapadają w sesji głównej.
- Recenzja kończy się dokładnie jedną linią: `WERDYKT: PRZESZEDŁ`, gdy nie pozostał problem wymagający zmiany, albo `WERDYKT: WYMAGA POPRAWEK`. Pusty raport nie zastępuje werdyktu. Gdy po dwóch rundach poprawek nadal brak `PRZESZEDŁ`, wróć o etap: od szkieletu do źródeł, a od dokumentu do szkieletu.
