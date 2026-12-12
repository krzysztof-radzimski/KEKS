# Standard opracowania 5w5

To jest wspólny przewodnik autora i recenzenta. `AGENTS.md` określa twarde granice i trasę pracy, a ten plik definiuje jakość treści oraz styl. Nie twórz równoległych checklist; powtarzający się problem zastępuje mniej użyteczną pozycję w sekcji 5 zamiast wydłużać listę.

## 1. Zasady pracy z tekstem

1. **Najpierw źródła, potem teza.** Brzmienie tekstu EIB ustal w `Bible.json`. Egzegezę, kontekst i strukturę oprzyj na kilku zweryfikowanych komentarzach z Logos, zaczynając od serii, którym użytkownik nadał priorytet, i udokumentuj w lokalnym `Commentary.md`. Gdy komentarze się różnią, zapisz stanowiska i rację wyboru. Braku źródła nie zastępuj domysłem.
2. **Struktura opisuje ruch autora.** Podział ma pokazać, jak kolejne części rozwijają argument, narrację albo obraz; same etykiety tematów nie wystarczą.
3. **GMF wynika ze struktury i wskazuje fragment.** Jedno dobre zdanie składa sens elementów Struktury w sens całego fragmentu i odpowiada na dwa pytania: co jest głównym przedmiotem fragmentu i co autor o nim twierdzi. Po samym GMF, bez odnośnika, czytelnik znający Biblię ma rozpoznać, o który fragment Pisma chodzi.
4. **ORPS pozostaje historyczny.** Jedno zdanie określa odpowiedź pierwszych adresatów. Nie wpisuj do niego współczesnego czytelnika.
5. **Zastosowanie zachowuje kierunek ORPS.** W szkielecie poprowadź jawnie most od sytuacji pierwszych odbiorców, przez trwałą zasadę, do dzisiejszej sytuacji i uwzględnij różnice między nimi. W gotowym tekście z tego mostu wynikają jasne pytania konfrontujące.
6. **Teologia biblijna wyjaśnia powiązania.** Każdy odnośnik kanoniczny objaśnij. Gdy pozwalają na to tekst i komentarz, pokaż, co fragment wyjaśnia o osobie, dziele lub panowaniu Chrystusa.
7. **Stopień pewności ma pozostać widoczny.** Możliwości przedstawione w komentarzu jako niejednoznaczne zachowaj jako możliwości. Nie zmieniaj „może” w „na pewno”.
8. **Cytat i własna proza są rozdzielone.** Cytat EIB przepisuj dokładnie i oznaczaj. Cytat spoza badanego fragmentu połącz bezpośrednio z odnośnikiem; zwrot wyróżniony, który nie jest cytatem, zapisz bez cudzysłowu albo kursywą. Poza cytatem pisz naturalną polszczyzną, nie składnią przekładu ani angielskiego komentarza.

## 2. Bramka przed prozą

Przed rozwinięciem akapitów przygotuj w szkielecie `5w5.md`:

- zwięzły kontekst całej księgi (autor, czas powstania, pierwsi adresaci, ton) oraz potrzebny kontekst przed fragmentem i po nim;
- podział na części z zakresami wersetów oraz funkcją każdej części;
- jednozdaniowe GMF, które przeszło test rozpoznawalności z sekcji 3, oraz jednozdaniowe ORPS;
- 2–4 najważniejsze twierdzenia egzegetyczne z kotwicami;
- powiązania kanoniczne wraz z rodzajem związku;
- planowane cytaty skopiowane znakowo z `Bible.json` i połączone z odnośnikami;
- most zastosowania: pierwotni odbiorcy → trwały kierunek → współczesny odbiorca;
- niejasności, których źródła nie pozwalają rozstrzygnąć.

Obserwację tekstową można zakotwiczyć w konkretnym wersecie. Wniosek o znaczeniu, kontekście albo stopniu pewności musi mieć również kotwicę w stabilnej sekcji lokalnego `Commentary.md`, która rzeczywiście uzasadnia całe twierdzenie. Każdy kandydacki tekst kanoniczny przeczytaj wraz z kontekstem w `Bible.json`; nie dobieraj go wyłącznie z pamięci. Podobne słowo lub luźne skojarzenie nie jest kotwicą. Oznaczenia robocze usuń podczas redakcji finalnej.

Roboczy zapis mieści się w pięciu docelowych częściach: w Kontekście oznacz `KSIĘGA`, `TOK` i `SYTUACJA`; w Strukturze podaj zakres, jednozdaniowy sens i względną wagę każdej części; w Teologii biblijnej zapisuj `TEZA — KOTWICA — RODZAJ ZWIĄZKU`; w Zastosowaniu zapisz trzy ogniwa mostu. Niejasność umieść przy tezie, której dotyczy. Sekcja GMF + ORPS zawiera już wtedy wyłącznie dwa wymagane pola.

Orientacyjna waga tekstu to: Kontekst 15%, Struktura 10%, GMF + ORPS 10%, Teologia biblijna 35% i Zastosowanie 30%. To narzędzie planowania, nie kwoty do sztucznego wypełnienia; proporcje zmień, gdy charakter fragmentu tego wymaga.

## 3. Pięć części

### Kontekst

Zacznij od bardzo zwięzłego, prosto ujętego kontekstu całej księgi. Odpowiedz w kilku krótkich zdaniach, kto ją napisał, kiedy powstała, do kogo była skierowana (pierwszy adresat i szerszy krąg odbiorców) i jaki ma ton. Oprzyj te dane na wstępach komentarzy zapisanych w `Commentary.md`. Gdy komentarze się różnią, np. w datowaniu, pokaż rozrzut jednym prostym zdaniem zamiast wybierać jedną datę.

Potem podaj tylko dane potrzebne do zrozumienia fragmentu: miejsce w toku księgi, sytuację historyczno-literacką, to, co poprzedza tekst i do czego on prowadzi. Tło bez wpływu na odczytanie fragmentu pomiń.

### Struktura

Przedstaw syntetyczny podział z zakresami wersetów na kilka głównych ruchów tekstu. Werset, który tylko wprowadza mowę, pieśń albo scenę, dołącz do części, którą otwiera, np. Łk 1:67 do pierwszej strofy pieśni Zachariasza. Każdy element struktury to zakres i jedno zdanie, które ujmuje sens tej części w całości fragmentu.

Podmiotem tego zdania jest ten, kto w tej części mówi albo działa, np. „W pierwszej strofie Zachariasz w mocy Ducha Świętego zapowiada, że…”, „Paweł nakazuje Tymoteuszowi…”, „Bóg odpowiada…”. Nie czyń podmiotem części tekstu ani jej funkcji literackiej, jak w zdaniach „strofa błogosławi Boga” albo „wzrost Jana zamyka opowieść”. Zdanie mówi prosto, co ta osoba głosi albo czyni i po co, np. zapowiada, uzasadnia polecenie, ostrzega albo wzywa do odpowiedzi. Nie streszcza treści wersetów. Nie dopisuj do elementu kolejnych zdań ani cytatów. Szczegóły przenieś do innych części, a spory i zastrzeżenia zostaw w szkielecie. Nie twórz komentarza werset po wersecie.

### GMF + ORPS

GMF ma być kompletne, konkretne i swoiste dla badanego tekstu. Po samym zdaniu, bez odnośnika, czytelnik znający Biblię ma rozpoznać, o który fragment Pisma chodzi. Dlatego GMF wyraża myśl w kategoriach tego tekstu. W mowie, pieśni albo liście nazywa tego, kto mówi, a w razie potrzeby także adresata. W narracji nazywa tego, kto działa, i wydarzenie. Twierdzenie tekstu wyraża przez osoby, wydarzenia lub obrazy właściwe temu fragmentowi. Ogólna prawda o Bogu, która pasuje do wielu tekstów, nie jest GMF. Ponadczasową zasadę wyprowadź dopiero w moście zastosowania. Swoistość dają osoby i twierdzenie właściwe tylko temu tekstowi, a nie dokładanie kolejnych szczegółów.

Zbuduj GMF ze zdań o sensie elementów Struktury, tak by ujęło ich wspólny sens, zamiast skleić je w listę. Potem wykonaj test rozpoznawalności. Zakryj odnośnik i sprawdź, czy GMF nie pasuje równie dobrze do sąsiedniej perykopy, tekstu paralelnego albo fragmentu o podobnym temacie. Dla Łk 1:67–80 są to zwłaszcza pieśń Marii (Łk 1:46–55) i słowa Symeona (Łk 2:29–35). GMF przechodzi test, gdy wskazuje wyłącznie badany fragment. Wzory użytkownika:

- **Jo 3:1–10** — „Upamiętanie Niniwijczyków wskutek zwiastowania Jonasza prowadzi do okazania Bożego miłosierdzia”.
- **Łk 1:67–80** — „Zachariasz prorokuje w mocy Ducha, że jego syn Jan poprzedzi zapowiedzianego w ST Mesjasza, źródło ufności, niosąc odpuszczenie grzechów i ratunek swemu ludowi”.

ORPS opisuje zamysł autora wobec pierwszych adresatów i nie powtarza GMF innymi słowami. Prostymi słowami nazywa konkretne reakcje, np. pewność, przyjęcie przebaczenia, ufność albo służbę, bez wtrąceń i zastrzeżeń.

### Teologia biblijna

Pokaż miejsce fragmentu w rozwoju przesłania Biblii. Wyjaśnij kierunek związku z innymi tekstami: wcześniejsza obietnica, rozwinięcie tematu, kontrast, wypełnienie albo skutek dzieła Chrystusa. Nie buduj argumentu sprzecznego z lokalnym komentarzem.

Każde powiązanie zapisz jako osobny punkt: pogrubiony odnośnik, np. **Rdz 22:16–17**, półpauza i jedno zdanie z myślą teologii biblijnej, bez cytatów. Punkty ułóż w kolejności ksiąg biblijnych, a w obrębie księgi według rozdziałów i wersetów.

### Zastosowanie

Wyprowadź konkretną odpowiedź w przekonaniach, postawie lub działaniu. Zastosowanie ma wynikać z GMF i zachowywać kierunek ORPS, ale nie może ignorować różnicy między pierwotną a współczesną sytuacją.

W `5w5.md`, PDF i DOCX zapisz zastosowanie jako jasne pytania konfrontujące. Nie poprzedzaj ich zdaniami, które nakreślają kontekst, bo odbiorca zna go już z wcześniejszych części. Takie pytania wzywają do osobistej odpowiedzi, więc nie są pytaniami retorycznymi w rozumieniu sekcji 4 i kodu KAZANIE.

Każdą sprawę zapisz w osobnym punkcie. Rozdziel pytania, które wzywają do różnych odpowiedzi, np. o wdzięczność za to, co Bóg już uczynił, i o ufność, że dopełni swoje obietnice. W jednym punkcie zostaw drugie pytanie tylko wtedy, gdy pogłębia pierwsze.

## 4. Styl i miara

- Pisz zwartą, naturalną i precyzyjną polszczyzną analityczną, nie kaznodziejską.
- Pisz o Bogu z czcią. W prozie własnej używaj formy „Pan Jezus”. Samo imię zostaw w cytacie EIB oraz w zdaniu, które orzeka o Nim tytuł, np. „Jezus jest Mesjaszem i Panem”. O działaniu Boga pisz słowami odpowiedniej wagi, np. „uczynił”, a nie „zrobił”.
- Wyjaśniaj termin przy pierwszym użyciu; nie eksponuj żargonu ani języków oryginalnych bez potrzeby.
- Oddzielaj obserwację tekstu od wniosku interpretacyjnego słowami odpowiadającymi poziomowi pewności.
- Nie przywołuj komentatora jako autorytetu w finalnym `5w5.md`; wtapiaj udokumentowany wniosek w wywód.
- Nie powtarzaj obszernie `Bible.md` ani lokalnego `Commentary.md`.
- Nie dodawaj anegdot, modlitwy, apelu, serii pytań retorycznych, osobnego wstępu ani zakończenia.
- Cel to 650–850 słów bez nagłówków. Przekroczenie 900 wymaga wyraźnego polecenia użytkownika.
- W treści używaj odnośników `2Tm 2:20–26`; przecinek i zwykły łącznik pozostają wyłącznie w nazwie katalogu `2Tm 2,20-26`.

W `5w5.pdf` streść gotowe opracowanie w dwóch kolumnach. Tytuł konspektu PDF i DOCX brzmi „Konspekt studium biblijnego – <odnośnik>”. Gdy fragment ma utrwaloną nazwę, np. Benedictus, Magnificat albo Nunc dimittis, dopisz ją w nawiasie po odnośniku: „Łk 1:67–80 (Benedictus)”. Tytuł `5w5.md` pozostaje bez nazwy. W lewej kolumnie podaj kolejno Kontekst, Strukturę, Główne przesłanie, Oczekiwaną reakcję odbiorców, Teologię biblijną i Zastosowanie. W prawej użyj krótkich punktów. W strukturze przy każdym zakresie podaj jedno zdanie o sensie części, bez streszczenia. Wiersze GMF, ORPS, Teologii biblijnej i Zastosowania zapisz według sekcji 3: GMF i ORPS po jednym pełnym zdaniu, Teologię biblijną jako punkty „odnośnik — jedno zdanie” w kolejności ksiąg, a Zastosowanie jako same pytania konfrontujące. Zachowaj kierunek argumentu, uzasadnione związki z innymi miejscami Biblii i stopień pewności tez. Konspekt ma się zmieścić na czytelnej stronie A4 i wspierać prezentację trwającą 3–5 minut.

## 5. Dziesięć błędów, które blokują jakość

1. **TEMATY:** struktura jest listą tematów albo streszczeniem treści, a nie ruchem tekstu ujętym w jednym zdaniu o sensie każdej części.
2. **GMF-OGÓLNE:** po samym GMF nie da się rozpoznać fragmentu, bo podaje ogólną prawdę bez mówiącego, osób, wydarzenia lub obrazu tego tekstu, albo GMF pomija główną część badanego tekstu.
3. **GMF-LISTA:** GMF skleja szczegóły bez nadrzędnego twierdzenia.
4. **ORPS-APLIKACJA:** ORPS mówi już o współczesnym czytelniku.
5. **BRAK-KOTWICY:** teza egzegetyczna nie ma oparcia w wersecie ani komentarzu.
6. **NADINTERPRETACJA:** niepewną możliwość przedstawiono jako fakt albo szczegół obrazu został nadmiernie rozwinięty.
7. **KANON-LISTA:** odnośniki kanoniczne nie mają objaśnionego związku z fragmentem.
8. **DOCZEPKA:** Chrystus lub zastosowanie pojawiają się bez związku z GMF i ruchem tekstu.
9. **KALKA:** proza brzmi jak przekład Biblii albo angielskiego komentarza.
10. **KAZANIE:** tekst przechodzi w apel, homilię, retoryczne pytania lub dewocyjne zakończenie.

Pięć wzorców korekty:

- `GMF-OGÓLNE` — źle: „Wierny obietnicom Bóg już nawiedził swój lud w Zbawcy z domu Dawida…”, czyli ogólna prawda bez mówiącego, która pasuje też do pieśni Marii i słów Symeona; dobrze: wzór dla Łk 1:67–80 z sekcji 3, który nazywa Zachariasza, Jana i Mesjasza.
- `KALKA` — źle: „Paweł mówi Tymoteuszowi oczyszczać siebie”; dobrze: „Paweł nakazuje Tymoteuszowi dbać o czystość życia”.
- `NADINTERPRETACJA` — źle: „drewniane naczynia to fałszywi nauczyciele”; dobrze: „tekst nie rozstrzyga tożsamości naczyń niezaszczytnych”.
- `KANON-LISTA` — źle: „por. Rz 9:21; 2 Kor 4:7”; dobrze: „Rz 9:21 używa podobnego obrazu dla innego celu, dlatego nie narzuca znaczenia temu fragmentowi”.
- `DOCZEPKA` — źle: końcowe zdanie o Chrystusie bez związku z argumentem; dobrze: pokaż konkretnie, jak panowanie lub dzieło Chrystusa uzasadnia wskazaną reakcję, albo pomiń ten wątek.

## 6. Samokontrola po każdej części

1. Które zdanie tej części jest konieczne do wykazania GMF, a które można usunąć bez straty?
2. Czy każde twierdzenie o znaczeniu tekstu ma kotwicę i zachowuje stopień pewności źródła?
3. Czy ta część wykonuje własne zadanie, zamiast przejmować rolę innej części albo powtarzać jej treść?

## 7. Protokół niezależnej recenzji

Recenzent nie edytuje plików. Najpierw odpowiada na pięć pytań:

1. Czy podział obejmuje każdy werset, a każdy element jednym zdaniem ujmuje sens części w ruchu tekstu, z mówiącym lub działającym jako podmiotem, bez streszczania?
2. Czy GMF wynika ze Struktury, jednym dobrym zdaniem wyraża sens całego fragmentu, a nie listę szczegółów, i czy po samym GMF, bez odnośnika, rozpoznasz badany fragment?
3. Czy ORPS pozostaje reakcją pierwszych odbiorców?
4. Czy każda kluczowa teza ma wystarczającą kotwicę i zachowuje stopień pewności źródła?
5. Czy powiązania kanoniczne oraz most zastosowania wynikają z GMF?

Zgłasza najwyżej ustalony dla fazy limit problemów, po jednym w wierszu:

```text
[miejsce] KOD | problem | kotwica albo BRAK | konieczna korekta
```

Używa wyłącznie kodów z sekcji 5 oraz kodów fazowych jawnie podanych w skillu. Kończy dokładnie jedną linią: `WERDYKT: PRZESZEDŁ`, gdy nie pozostał problem wymagający zmiany, albo `WERDYKT: WYMAGA POPRAWEK`. Pusty raport nie zastępuje werdyktu.

## 8. Utrzymanie standardu

Lista w sekcji 5 ma zawsze dziesięć pozycji. Nowy błąd trafia do niej dopiero po wystąpieniu w co najmniej dwóch opracowaniach i zastępuje pozycję najmniej użyteczną. Jednorazową korektę napraw w tekście, nie rozbudowuj przez nią workflow.
