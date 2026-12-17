# Standard opracowania 5w5

Wspólny standard autora i recenzenta pięciominutówki 5w5. Nie twórz równoległych list kontrolnych.

## 1. Szkielet

Szkielet to roboczy plik Markdown w `<TEMP>`. Konspekt DOCX powstaje dopiero z zatwierdzonego szkieletu. Szkielet ma dokładnie taką budowę:

```markdown
# <ODNOŚNIK> – 5w5

## 1. Kontekst

## 2. Struktura

## 3. GMF + ORPS

**GMF:** Jedno pełne zdanie.

**ORPS:** Jedno pełne zdanie.

## 4. Teologia biblijna

## 5. Zastosowanie
```

Między tytułem a sekcją 1 nie ma żadnego tekstu. Sekcja 3 zawiera wyłącznie pola GMF i ORPS w ich docelowym brzmieniu. Sekcje 1, 2, 4 i 5 zaczynają się od punktów w docelowej postaci z §2, w wierszach zaczynających się od `- `. Pod punktami stoją notatki robocze, każda w wierszu zaczynającym się od `> `:

- w Kontekście oznaczenia `KSIĘGA` (autor, czas powstania, adresaci, ton), `TOK` (miejsce w księdze, co poprzedza fragment i do czego prowadzi) i `SYTUACJA` (dane historyczno-literackie potrzebne do odczytania). W 5w5 całej księgi `TOK` to miejsce księgi w kanonie i w dziejach zbawienia, a `SYTUACJA` obejmuje położenie autora i odbiorców, okoliczności i cel powstania księgi wraz z podstawą tych ustaleń w komentarzach.
- w Strukturze wiersze `PODZIAŁ – <komentarz> – <zakresy części> – <kotwica>` dla każdego komentarza, który podaje podział, potem wybrany podział z uzasadnieniem i względna waga każdej części;
- w Teologii biblijnej wiersze `TEZA – KOTWICA – RODZAJ ZWIĄZKU`;
- w Zastosowaniu most w trzech ogniwach: pierwotni odbiorcy → trwały kierunek → współczesny odbiorca;
- w sekcji, której dotyczą, 2–4 najważniejsze twierdzenia egzegetyczne z kotwicami, planowane cytaty z odnośnikami i niejasności, których źródła nie rozstrzygają.

Do konspektu trafiają wyłącznie punkty oraz pola GMF i ORPS. Notatki zostają w szkielecie.

Obserwację tekstową kotwiczy werset. Wniosek o znaczeniu, kontekście albo stopniu pewności wymaga też kotwicy w konkretnej sekcji `Commentary.md`, która uzasadnia całe twierdzenie. Kotwicę w komentarzu zapisuj w odwróconych apostrofach, np. `` `Commentary.md › Mounce › Comment (2 Tim 4:1–2)` ``; bramka nie traktuje jej treści jak odnośnika EIB. Każdy kandydacki tekst kanoniczny przeczytaj z kontekstem w `Bible.json`, a nie dobieraj go z pamięci. Podobne słowo ani luźne skojarzenie nie jest kotwicą.

Orientacyjna waga treści: Kontekst 15%, Struktura 10%, GMF i ORPS 10%, Teologia biblijna 35%, Zastosowanie 30%. To narzędzie planowania, a nie kwoty do wypełnienia. Zmień proporcje, gdy wymaga tego fragment.

## 2. Sześć wierszy konspektu

### Kontekst

Pierwszy punkt bardzo zwięźle i prosto ujmuje kontekst całej księgi: kto ją napisał, kiedy powstała, do kogo była skierowana (pierwszy adresat i szerszy krąg odbiorców) oraz jaki ma ton. Oprzyj te dane na wstępach komentarzy z `Commentary.md`. Gdy komentarze się różnią, np. w datowaniu, pokaż rozrzut jednym prostym zdaniem zamiast wybierać jedną datę.

Przy opracowaniu fragmentu dalsze punkty podają tylko dane potrzebne do jego zrozumienia: gatunek, miejsce w toku księgi, sytuację historyczno-literacką, to, co poprzedza tekst, i to, do czego on prowadzi. Tło bez wpływu na odczytanie pomiń. Przy opracowaniu całej księgi zastosuj zasady z podsekcji „5w5 całej księgi”.

### Struktura

Przedstaw kilka głównych ruchów tekstu z zakresami wersetów, tak by pokazać, jak kolejne części rozwijają argument, narrację albo obraz. Części obejmują po kolei każdy werset, bez luk i nakładek. W narracji śledź sceny, napięcie i rozwiązanie, a w dyskursie twierdzenia, uzasadnienia, wnioski i wezwania. Werset, który tylko wprowadza mowę, pieśń albo scenę, dołącz do części, którą otwiera, np. Łk 1:67 do pierwszej strofy pieśni Zachariasza.

Granice części opieraj na podziałach z komentarzy i sprawdzaj je w tekście. Komentarze dzielą tekst z różną szczegółowością i bywają niezgodne, a gotowy zarys może zawierać błąd w zakresie. Odejście od ich podziałów, np. połączenie albo rozdzielenie części, uzasadnij w szkielecie sygnałem tekstu. Nagłówków z zarysu komentarza nie przepisuj, bo zwykle nazywają tematy, a punkt Struktury ujmuje ruch tekstu.

Każdy punkt to zakres i jedno zdanie, które ujmuje sens tej części w całości fragmentu: „ww. 3–4 – …” albo „w. 5 – …”. Podmiotem zdania jest ten, kto w tej części mówi albo działa, np. „W pierwszej strofie Zachariasz w mocy Ducha Świętego zapowiada, że…”, „Paweł nakazuje Tymoteuszowi…”, „Bóg odpowiada…”. Podmiotem nie jest część tekstu ani jej funkcja literacka, jak w zdaniach „strofa błogosławi Boga” albo „wzrost Jana zamyka opowieść”. Zdanie mówi prosto, co ta osoba głosi albo czyni i po co, np. zapowiada, uzasadnia polecenie, ostrzega albo wzywa do odpowiedzi. Nie streszcza wersetów, nie ma drugiego zdania ani cytatów. Szczegóły przenieś do innych wierszy, a spory i zastrzeżenia zostaw w szkielecie.

### Główne przesłanie (GMF)

Jedno dobre zdanie, zbudowane ze zdań Struktury, ujmuje ich wspólny sens, zamiast skleić je w listę. Odpowiada na dwa pytania: co jest głównym przedmiotem fragmentu i co autor o nim twierdzi.

GMF jest swoiste: po samym zdaniu, bez odnośnika, czytelnik znający Biblię rozpoznaje, o który fragment Pisma chodzi. Dlatego wyraża myśl w kategoriach tego tekstu. W mowie, pieśni albo liście nazywa tego, kto mówi, a w razie potrzeby adresata. W narracji nazywa tego, kto działa, i wydarzenie. Twierdzenie tekstu oddaje przez osoby, wydarzenia lub obrazy właściwe temu fragmentowi. Ogólna prawda o Bogu, która pasuje do wielu tekstów, nie jest GMF, a ponadczasowa zasada należy do mostu zastosowania. Swoistość dają osoby i twierdzenie właściwe temu tekstowi, a nie kolejne szczegóły.

Test rozpoznawalności: zakryj odnośnik i sprawdź, czy GMF nie pasuje równie dobrze do sąsiedniej perykopy, tekstu paralelnego albo fragmentu o podobnym temacie. Dla Łk 1:67–80 są to zwłaszcza pieśń Marii (Łk 1:46–55) i słowa Symeona (Łk 2:29–35). GMF przechodzi test, gdy wskazuje wyłącznie badany fragment. Wzory użytkownika:

- **Jo 3:1–10** – „Upamiętanie Niniwijczyków wskutek zwiastowania Jonasza prowadzi do okazania Bożego miłosierdzia”.
- **Łk 1:67–80** – „Zachariasz prorokuje w mocy Ducha, że jego syn Jan poprzedzi zapowiedzianego w ST Mesjasza, źródło ufności, niosąc odpuszczenie grzechów i ratunek swemu ludowi”.

### Oczekiwana reakcja odbiorców (ORPS)

Jedno zdanie opisuje zamysł autora wobec pierwszych adresatów, a nie współczesnego czytelnika. Nie powtarza GMF innymi słowami. Prostymi słowami nazywa konkretne reakcje, np. pewność, przyjęcie przebaczenia, ufność albo służbę, bez wtrąceń i zastrzeżeń. W opowiadaniu odróżnij reakcję postaci od odpowiedzi, o którą autor zabiega u czytelników.

### Teologia biblijna

Pokaż miejsce fragmentu w rozwoju przesłania Biblii. Każde powiązanie wyjaśnia kierunek związku z fragmentem: wcześniejsza obietnica, rozwinięcie tematu, kontrast, wypełnienie albo skutek dzieła Chrystusa. Gdy pozwalają na to tekst i komentarze, pokaż, co fragment wyjaśnia o osobie, dziele lub panowaniu Chrystusa. Nie buduj argumentu sprzecznego z wyciągiem komentarza.

Każde powiązanie to osobny punkt: odnośnik, spacja, półpauza (–), spacja i jedno zdanie z myślą teologii biblijnej, bez cytatów, np. „Rdz 22:16–17 – Bóg przysiągł Abrahamowi…”. Punkty idą w kolejności ksiąg biblijnych, a w obrębie księgi według rozdziałów i wersetów.

### Zastosowanie

Zastosowanie wynika z GMF, zachowuje kierunek ORPS i nie pomija różnicy między pierwotną a współczesną sytuacją. Most od pierwszych odbiorców do dzisiejszych zostaje w szkielecie.

W konspekcie Zastosowanie to same jasne pytania konfrontujące, bez zdań nakreślających kontekst, bo odbiorca zna go z wcześniejszych wierszy. Każda sprawa ma osobny punkt. Rozdziel pytania, które wzywają do różnych odpowiedzi, np. o wdzięczność za to, co Bóg już uczynił, i o ufność, że dopełni swoje obietnice. Drugie pytanie zostaje w tym samym punkcie tylko wtedy, gdy pogłębia pierwsze. Pytania wzywają do osobistej odpowiedzi, więc nie są pytaniami retorycznymi w rozumieniu kodu KAZANIE.

### 5w5 całej księgi

5w5 całej księgi ogląda księgę z lotu ptaka. Pomija szczegóły perykop i ujmuje ruch całej księgi. Zależność wierszy jest ta sama co przy fragmencie: Struktura prowadzi do GMF, a GMF wyznacza ORPS i Zastosowanie. Miara z §3 obowiązuje bez zmian. Wiersze różnią się tak:

- **Kontekst** zacznij od autora, czasu powstania, adresatów i tonu księgi. Wyjaśnij, w jakiej sytuacji byli autor i pierwsi odbiorcy, co skłoniło autora do pisania i jaki miał cel. Z tła historycznego, społecznego, kulturowego i religijnego wybierz tylko fakty potrzebne do zrozumienia tych okoliczności. Odróżnij czas opisywanych wydarzeń od czasu powstania księgi. Krótko umiejsców księgę w kanonie i w dziejach zbawienia.

  Nie omawiaj tu treści księgi, nie streszczaj jej argumentacji ani nie wykładaj jej nauczania. Możesz powołać się na sam tekst jako świadectwo sytuacji lub celu, np. Łk 1:1–4 albo J 20:31. Gdy powodem napisania listu był spór, podaj tylko tyle szczegółów, ile potrzeba, by zrozumieć, dlaczego autor zabrał głos. Przebieg jego odpowiedzi pokaż w Strukturze.

  W 2Kor wiadomość, którą Tytus przyniósł Pawłowi z Koryntu (2Kor 7:5–7), wyjaśnia okoliczności napisania listu. Porównanie nauczania o mocy Boga w obu listach do Koryntian należy do Teologii biblijnej.

- **Struktura:** 3–7 dużych bloków. Punkt ma zakres z rozdziałami i jedno zdanie, np. „1:1–2:13 – …”. Granice bloków bierz z zarysów księgi w komentarzach i sprawdzaj w sygnałach tekstu, np. zmianie adresata, gatunku albo miejsca akcji, formułach przejścia i klamrach kompozycyjnych. Podmiotem zdania jest autor albo główny działający. Nie wyliczaj perykop.
- **GMF:** jedno zdanie o przesłaniu całej księgi, zbudowane ze zdań Struktury. Test rozpoznawalności przeprowadź wobec ksiąg o podobnym temacie, adresacie albo gatunku, np. 2Tm wobec 1Tm i Tt, a Łk wobec Mt, Mk i Dz.
- **ORPS:** reakcja pierwszych adresatów na całą księgę, zgodna z jej celem.
- **Teologia biblijna:** miejsce księgi w przesłaniu Biblii: na jakie wcześniejsze obietnice i tematy odpowiada, co wnosi o osobie i dziele Chrystusa i gdzie dalsze księgi rozwijają jej przesłanie.
- **Zastosowanie:** pytania wynikające z GMF i ORPS księgi, a nie z pojedynczych perykop.

## 3. Styl i miara

- Pisz zwartą, naturalną i precyzyjną polszczyzną analityczną, a nie kaznodziejską.
- Unikaj wtrąceń rozbijających zdanie. Gdy potrzebujesz myślnika, stosuj półpauzę zgodnie z regułą 7 w `AGENTS.md`. W Strukturze i Teologii biblijnej oddziel nią odnośnik od zdania, np. `1:1–2:13 – Paweł…`.
- Pisz o Bogu z czcią. We własnej prozie używaj formy „Pan Jezus”. Samo imię zostaw w cytacie EIB i w zdaniu, które orzeka o Nim tytuł, np. „Jezus jest Mesjaszem i Panem”. O działaniu Boga pisz słowami odpowiedniej wagi, np. „uczynił”, a nie „zrobił”.
- Wyjaśniaj termin przy pierwszym użyciu. Nie eksponuj żargonu ani języków oryginalnych bez potrzeby.
- Oddzielaj obserwację tekstu od wniosku interpretacyjnego słowami, które oddają poziom pewności. Możliwość przedstawioną w komentarzu jako niejednoznaczną zachowaj jako możliwość: „może” nie staje się „na pewno”.
- Cytat EIB ujmij w cudzysłów „…”. Cytat spoza badanego fragmentu ma bezpośrednio po sobie odnośnik, np. „…” (2Tm 4:9). Zwrot wyróżniony, który nie jest cytatem, zapisz bez cudzysłowu. Poza cytatem pisz naturalną polszczyzną, nie składnią przekładu ani angielskiego komentarza.
- Nie przywołuj komentatora jako autorytetu. Udokumentowany wniosek wtapiaj w wywód.
- Nie powtarzaj obszernie `Bible.md` ani `Commentary.md`.
- Nie dodawaj anegdot, modlitwy, apelu, serii pytań retorycznych, wstępu ani zakończenia.
- Treść konspektu (bez tytułu i etykiet wierszy) ma 650–850 słów. Ponad 900 słów wymaga wyraźnego polecenia użytkownika.

## 4. Postać DOCX

- Tytuł brzmi „Konspekt studium biblijnego – <odnośnik>”. Gdy fragment ma utrwaloną nazwę, np. Benedictus, Magnificat albo Nunc dimittis, dopisz ją w nawiasie: „Konspekt studium biblijnego – Łk 1:67–80 (Benedictus)”. W 5w5 całej księgi zamiast odnośnika stoi pełna nazwa księgi z pola `bname` w `Bible.json`, np. „Konspekt studium biblijnego – Drugi List św. Pawła do Tymoteusza”.
- Pod tytułem stoi tylko tabela o dwóch kolumnach i sześciu wierszach z etykietami KONTEKST, STRUKTURA, GŁÓWNE PRZESŁANIE, OCZEKIWANA REAKCJA ODBIORCÓW, TEOLOGIA BIBLIJNA i ZASTOSOWANIE.
- Wiersze Kontekst, Struktura, Teologia biblijna i Zastosowanie to listy punktowane, jeden punkt w akapicie. Zakres w Strukturze i odnośnik w Teologii biblijnej są pogrubione. GMF i ORPS to pojedyncze akapity bez listy.

## 5. Dziesięć błędów, które blokują jakość

1. **TEMATY:** Struktura jest listą tematów albo streszczeniem treści, a nie ruchem tekstu ujętym w jednym zdaniu o sensie każdej części.
2. **GMF-OGÓLNE:** po samym GMF nie da się rozpoznać fragmentu, bo GMF podaje ogólną prawdę bez mówiącego, osób, wydarzenia lub obrazu tego tekstu, albo pomija główną część tekstu.
3. **GMF-LISTA:** GMF skleja szczegóły bez nadrzędnego twierdzenia.
4. **ORPS-APLIKACJA:** ORPS mówi już o współczesnym czytelniku.
5. **BRAK-KOTWICY:** teza egzegetyczna nie ma oparcia w wersecie ani komentarzu.
6. **NADINTERPRETACJA:** niepewną możliwość przedstawiono jako fakt albo szczegół obrazu został nadmiernie rozwinięty.
7. **KANON-LISTA:** odnośniki kanoniczne nie mają objaśnionego związku z fragmentem.
8. **DOCZEPKA:** Chrystus lub zastosowanie pojawiają się bez związku z GMF i ruchem tekstu.
9. **KALKA:** proza brzmi jak przekład Biblii albo angielskiego komentarza.
10. **KAZANIE:** tekst przechodzi w apel, homilię, retoryczne pytania lub dewocyjne zakończenie.

Pięć wzorców korekty:

- `GMF-OGÓLNE` – źle: „Wierny obietnicom Bóg już nawiedził swój lud w Zbawcy z domu Dawida…”, czyli ogólna prawda bez mówiącego, która pasuje też do pieśni Marii i słów Symeona; dobrze: wzór dla Łk 1:67–80 z sekcji 2, który nazywa Zachariasza, Jana i Mesjasza.
- `KALKA` – źle: „Paweł mówi Tymoteuszowi oczyszczać siebie”; dobrze: „Paweł nakazuje Tymoteuszowi dbać o czystość życia”.
- `NADINTERPRETACJA` – źle: „drewniane naczynia to fałszywi nauczyciele”; dobrze: „tekst nie rozstrzyga tożsamości naczyń niezaszczytnych”.
- `KANON-LISTA` – źle: „por. Rz 9:21; 2 Kor 4:7”; dobrze: „Rz 9:21 używa podobnego obrazu dla innego celu, dlatego nie narzuca znaczenia temu fragmentowi”.
- `DOCZEPKA` – źle: końcowe zdanie o Chrystusie bez związku z argumentem; dobrze: pokaż konkretnie, jak panowanie lub dzieło Chrystusa uzasadnia wskazaną reakcję, albo pomiń ten wątek.

## 6. Samokontrola po każdej części

1. Które zdanie tej części jest konieczne do wykazania GMF, a które można usunąć bez straty?
2. Czy każde twierdzenie o znaczeniu tekstu ma kotwicę i zachowuje stopień pewności źródła?
3. Czy ta część wykonuje własne zadanie, zamiast przejmować rolę innej części albo powtarzać jej treść?

## 7. Recenzja

Recenzent najpierw odpowiada na pięć pytań:

1. Czy podział obejmuje każdy werset, ma oparcie w podziałach komentarzy albo uzasadnione odejście od nich, a każdy punkt jednym zdaniem ujmuje sens części w ruchu tekstu, z mówiącym lub działającym jako podmiotem, bez streszczania?
2. Czy GMF wynika ze Struktury, jednym dobrym zdaniem wyraża sens całego fragmentu, a nie listę szczegółów, i czy po samym GMF, bez odnośnika, rozpoznasz badany fragment albo księgę?
3. Czy ORPS pozostaje reakcją pierwszych odbiorców?
4. Czy każda kluczowa teza ma wystarczającą kotwicę i zachowuje stopień pewności źródła?
5. Czy powiązania kanoniczne oraz most zastosowania wynikają z GMF?

W obu rodzajach recenzji 5w5 całej księgi sprawdź Kontekst według §2. Po pierwszym punkcie oceń, co każde zdanie wyjaśnia o okolicznościach powstania, celu lub miejscu księgi w kanonie i dziejach zbawienia. Streszczenie lub wykład zgłoś jako `ZASADA`, także gdy zajmuje tylko część zdania. Wskaż, co usunąć albo przenieść.

Recenzja ma dwa rodzaje:

- **Recenzja szkieletu** ocenia szkielet wobec `Bible.md`, `Commentary.md` i tego standardu. Zgłasza najwyżej 10 problemów.
- **Przegląd dryfu** porównuje eksport gotowego konspektu z punktami zatwierdzonego szkieletu i źródłami, a przy korekcie także ze stanem bazowym. Tezę spoza szkieletu wiąże z kotwicą albo zgłasza jako `BRAK-KOTWICY`. Zmianę sensu, zakresu lub pewności GMF zgłasza kodem `DRYF-GMF`. Zgłasza najwyżej 12 problemów.

Problemy wypisuje po jednym w wierszu. Używa kodów z sekcji 5, kodu `DRYF-GMF` i kodu `ZASADA` dla naruszenia reguły z §2–4, którego nie obejmuje żaden inny kod. Nie dopisuje uwag dla wypełnienia limitu.

```text
[miejsce] KOD | problem | kotwica albo BRAK | konieczna korekta
```

## 8. Utrzymanie standardu

Lista w sekcji 5 ma zawsze dziesięć pozycji. Nowy błąd trafia do niej dopiero po wystąpieniu w co najmniej dwóch opracowaniach i zastępuje pozycję najmniej użyteczną. Jednorazową korektę napraw w tekście, a nie przez rozbudowę standardu.
