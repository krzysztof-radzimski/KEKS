---
name: write-sermon
description: "Przygotowuje po polsku kazanie ekspozycyjne KEKS w DOCX na podstawie dopracowanego 5w5 tej samej perykopy, a także poprawia albo recenzuje istniejące kazanie. Używaj przy tworzeniu, poprawie lub recenzji kazania na wskazaną perykopę."
---

# Kazanie ekspozycyjne KEKS

Przeczytaj `AGENTS.md`, `tools/keks_method.md` oraz `tools/keks_zasady.md`. Ustal perykopę i zakres zlecenia. Jeżeli nie da się ustalić perykopy, poproś o odnośnik.

- **Nowe kazanie** lub **sam plan**. Wykonaj etapy 1–2. Pełne kazanie kontynuuj w etapach 3–4. Wracając do przyjętego planu, sprawdź jego aktualność i zachowaj kopię przed pisaniem.
- **Poprawa**. Zachowaj w `<TEMP>` eksport stanu bazowego według kroku 4.2 oraz wynik kontroli. Zmieniaj wyłącznie zamówiony zakres. Przy korekcie bez wpływu na przesłanie, ton, oczekiwaną przemianę i tok przejdź od sprawdzenia potrzebnych źródeł do kroku 3.2, potem zleć recenzję różnicy wobec bazy. Nie przebudowuj planu dla pojedynczej poprawki.
- **Sama recenzja**. Wykonaj wyłącznie sekcję „Recenzja istniejącego kazania” na końcu. Nie twórz ani nie zmieniaj plików w projekcie.

## 1. Podstawa

1. Sprawdź, czy istnieje `5w5/<SKRÓT>/<FRAGMENT>/<FRAGMENT> - 5w5.docx`. Jeśli przed nowym kazaniem trzeba dopiero przygotować konspekt, wykonaj `$write-5w5`. Po przygotowaniu go w tym samym zleceniu uzyskaj akceptację użytkownika przed przejściem do kazania.
2. Przeczytaj perykopę z sąsiedztwem i zapisz własne obserwacje. Dopiero teraz sprawdź rozstrzygnięcia konspektu i wyciągi według §1 standardu. Gdy brakuje materiału lub potwierdzenia Priority do nowej pracy, użyj `$extract-5w5-sources`. Utwórz brakujący katalog kazania. Uruchom `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>" --phase sources` i `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>"`. Rozstrzygnij braki podstawy przed planem. Zastane usterki redakcyjne konspektu zgłoś, nie poprawiaj go bez polecenia.
3. Zapisz treść konspektu przez `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --export-outline "<TEMP>/konspekt-5w5-1.md"`. Gdy tekst lub źródła podważają sens zatwierdzonego wiersza, pokaż użytkownikowi rozbieżność z podstawą i uzyskaj rozstrzygnięcie. Po zleconej korekcie przez `$write-5w5` ponów kontrolę i eksport do kolejnego pliku.

## 2. Szkielet i recenzja R0

1. Zapisz `kazania/<SKRÓT>/<FRAGMENT>/szkielet.md` według §2 standardu. Zachowaj tok, ton i cel perykopy. Sprawdź obie rewizje, sformułuj myśl i odpowiedź dla dzisiejszych słuchaczy. Wybierz, co wyrazić, wyjaśnić, zilustrować, zastosować i podsumować. Nadaj każdej części tyle miejsca, ile wymaga jej rola. Przy poprawie zachowaj ustalenia i ręczne zmiany w istniejącym planie.
2. Uruchom `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>" --phase outline`.
3. Po kodzie 0 zleć recenzję R0 (§4) wobec najnowszego eksportu 5w5 i źródeł. Wróć do planu po uzasadnionych uwagach. Gdy użytkownik zastrzegł sobie akceptację, pokaż mu plan i zaczekaj na decyzję.
4. Po pozytywnej recenzji zachowaj kopię jako `<TEMP>/szkielet-zatwierdzony.md`. Gdy zamówiono tylko plan, zakończ raportem na tym etapie.

## 3. Kazanie w DOCX

1. Nowe kazanie: `cp -n tools/kazanie.docx "kazania/<SKRÓT>/<FRAGMENT>/<FRAGMENT> - Kazanie.docx"` i `document_open`. Pierwszy program usuwa treść wzoru i dopisuje kazanie w układzie z §3 standardu. Kolejne programy dopisują dalsze części na końcu. Dziel programy według możliwości edytora. To przykład techniczny, nagłówki po czytaniu i wprowadzenie dobierz do perykopy.

   ```js
   doc.body.clear(); // tylko w pierwszym programie nowego kazania
   const added = doc.body.append([
     { text: "[[Tytuł kazania]]", style: "Title" },
     { text: "Księga Jonasza 3:1–10", style: "Subtitle" },
     { text: "[[Opcjonalne wprowadzenie]]", style: "Normal" },
     { text: "Czytanie", style: "Heading 2" },
     { text: "1 [[Tekst pierwszego wersetu z Bible.md]]", style: "Quote" },
     // Dopisz analogicznie pozostałe wersety aż do końca perykopy.
     { text: "[[Nagłówek wynikający z planu]]", style: "Heading 2" },
     { text: "[[Pierwszy akapit po czytaniu]]", style: "Normal" }
   ]);
   added.forEach(function (p) {
     const number = /^\d+ /.exec(p.text);
     if (p.style === "Quote" && number) p.font({ bold: true }, { from: 0, to: number[0].length - 1 });
   });
   ```

   Do czytania i cytatów nie stosuj `typography()` ani zamian, bo zmieniają brzmienie EIB.
2. Poprawa: otwórz istniejący plik i zmieniaj tylko akapity objęte poleceniem przez `setText`, `insertAfter` ze stylem sąsiada albo `remove()`.
3. Zmiana głównej myśli, tonu, oczekiwanej przemiany albo zasadniczego toku kazania wymaga powrotu do szkieletu i recenzji R0.

## 4. Kontrola końcowa

1. Uruchom `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>"`. Sprawdź każde rozpoznane nazwisko lub nawiązanie do literatury w kontekście. Samo podobieństwo słów nie rozstrzyga o ich roli.
2. Wyeksportuj tekst przez `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>" --export-text "<TEMP>/kazanie-1.md"`. Przy kolejnych eksportach zmieniaj numer. Zleć recenzję według §4 wobec zatwierdzonego szkieletu, aktualnego eksportu 5w5 i źródeł. Przy korekcie punktowej porównaj z bazą.
3. Przeczytaj całe kazanie w zakładce (`document_view`) w tempie mówienia. Sprawdź układ, przejścia i to, co słuchacz może zrozumieć po jednym usłyszeniu. Skreśl zdania, które niczego nie wnoszą, zachowując celowe powtórzenia. Po korektach powtarzaj kontrolę i recenzję według `AGENTS.md`.
4. Podaj stan źródeł i konspektu, wynik bramki i recenzji, uzasadnienia ostrzeżeń oraz orientacyjny czas. Przy korekcie rozróżnij wynik zmiany i zastane błędy całego dokumentu.

## Recenzja istniejącego kazania

Czytaj istniejące materiały. Uruchom bramkę kazania z kroku 4.1 z dodatkiem `--archive-review` i wykonaj eksport z kroku 4.2 do `<TEMP>`. Jeżeli jest konspekt, sprawdź go w tym samym trybie i wyeksportuj. Zleć recenzję dostępnych materiałów według §4. Gdy brak planu, porównuj tekst ze źródłami bez odtwarzania rzekomych wcześniejszych decyzji. Nie otwieraj innego dokumentu w zakładce dla samej oceny tekstu.

Odróżnij brak katalogu 5w5 (SER007), brak lub wadę DOCX 5w5 (DOC001) i brak planu lub kazania (SER001, sprawdź nazwę pliku). Nie pomijaj pozostałych błędów. Bez tekstu kazania nie oceniaj prozy. Przy ograniczonych źródłach określ zakres możliwego werdyktu.

W dawnych kazaniach występuje zbiorcze czytanie z podpisem BW lub EKU. Podpis identyfikuje przekład i deklarowany zakres. Do potwierdzenia słów i kompletności potrzeba właściwego przekładu dostarczonego przez użytkownika. Nie przypisuj go automatycznie pozostałym cytatom. Odchylenia od EIB przy cytatach bez oznaczenia wskaż do wyjaśnienia. Nie zmieniaj autorskiego przekładu ani brzmienia przy okazji innej korekty.
