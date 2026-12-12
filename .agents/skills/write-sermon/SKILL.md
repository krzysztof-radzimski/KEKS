---
name: write-sermon
description: "Przygotowuje po polsku kazanie ekspozycyjne KEKS w DOCX na podstawie dopracowanego 5w5 tej samej perykopy, a także poprawia albo recenzuje istniejące kazanie. Używaj przy tworzeniu, poprawie lub recenzji kazania na wskazaną perykopę."
---

# Kazanie ekspozycyjne KEKS

Przeczytaj w całości `tools/keks_zasady.md`. Gdy brak perykopy i nie wynika ona z kontekstu, poproś o odnośnik. Ustal tryb:

- **nowe kazanie**: pełne albo sam szkielet (wtedy kończysz na kroku 2.4). Pliku `<FRAGMENT> - Kazanie.docx` jeszcze nie ma.
- **poprawa**: zmieniasz istniejące kazanie tylko w zakresie polecenia, bez kopiowania wzoru i bez `doc.body.clear()`.
- **recenzja**: nie zmieniasz plików i nie tworzysz 5w5. Wynikiem są uwagi dla użytkownika.

## 1. Podstawa

1. Sprawdź, czy istnieje `5w5/<SKRÓT>/<FRAGMENT>/<FRAGMENT> - 5w5.docx`. Uznajesz je za dopracowane, gdy użytkownik zamawia kazanie na jego podstawie. Gdy go brak albo powstało w tym samym zleceniu, przygotuj je według `$write-5w5`, oddaj użytkownikowi i zacznij kazanie dopiero po jego akceptacji. W trybie recenzji brak 5w5 tylko odnotuj.
2. Gdy brak katalogu `kazania/<SKRÓT>/<FRAGMENT>/`, utwórz go. Uruchom `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>" --phase sources` i `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>"`. Błędy konspektu podaj w raporcie, ale nie poprawiaj go bez polecenia.
3. Zapisz treść konspektu: `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --export-outline "<TEMP>/konspekt-5w5.md"`.
4. Przeczytaj perykopę i wyciągi według §1 standardu. Gdy kazanie potrzebuje materiału spoza wyciągu, uzupełnij `Commentary.md` w katalogu 5w5 według `$extract-5w5-sources`. Gdy użytkownik zdecyduje o zmianie wiersza 5w5, popraw konspekt według `$write-5w5` i ponów eksport.

## 2. Szkielet i recenzja R0

1. Zapisz `kazania/<SKRÓT>/<FRAGMENT>/szkielet.md` według §2 standardu, a przy poprawie uzupełnij istniejący.
2. Uruchom `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>" --phase outline`.
3. Zleć recenzję R0 (§4) szkieletu wobec `<TEMP>/konspekt-5w5.md` i źródeł. Gdy użytkownik zastrzegł sobie akceptację planu, pokaż mu szkielet i zaczekaj na decyzję.
4. Zatwierdzony szkielet skopiuj jako `<TEMP>/szkielet-zatwierdzony.md`. Gdy wracasz do kazania po zamówieniu samego szkieletu, tę kopię tworzysz z `szkielet.md` w repozytorium.

## 3. Kazanie w DOCX

1. Nowe kazanie: `cp -n tools/kazanie.docx "kazania/<SKRÓT>/<FRAGMENT>/<FRAGMENT> - Kazanie.docx"` i `document_open`. Pierwszy program usuwa treść wzoru i dopisuje kazanie w układzie z §3 standardu. Kolejne programy dopisują dalsze części na końcu. Każdy program wnosi najwyżej około 2500 słów nowego tekstu.

   ```js
   doc.body.clear(); // tylko w pierwszym programie nowego kazania
   const added = doc.body.append([
     { text: "Tytuł kazania", style: "Title" },
     { text: "Księga Jonasza 3:1–10", style: "Subtitle" },
     { text: "Akapit wprowadzenia.", style: "Normal" },
     { text: "Czytanie", style: "Heading 2" },
     { text: "1 Tekst wersetu z Bible.md.", style: "Quote" },
     { text: "Kontekst", style: "Heading 2" },
     { text: "Akapit kontekstu.", style: "Normal" }
   ]);
   added.forEach(function (p) {
     const number = /^\d+ /.exec(p.text);
     if (p.style === "Quote" && number) p.font({ bold: true }, { from: 0, to: number[0].length - 1 });
   });
   ```

   Do czytania i cytatów nie stosuj `typography()` ani zamian, bo zmieniają brzmienie EIB.
2. Poprawa: otwórz istniejący plik i zmieniaj tylko akapity objęte poleceniem przez `setText`, `insertAfter` ze stylem sąsiada albo `remove()`.
3. Zmiana głównej myśli albo przebiegu kazania wymaga powrotu do szkieletu i recenzji R0.

## 4. Kontrola końcowa

1. Uruchom `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>"`. Gdy ostrzeżenie SER005 albo SER006 wskazuje słowo należące do sceny biblijnej, uzasadnij je zamiast zmieniać. Brak ostrzeżeń nie dowodzi siły prozy.
2. Wyeksportuj tekst: `python3 tools/qa_sermon.py "kazania/<SKRÓT>/<FRAGMENT>" --export-text "<TEMP>/kazanie-1.md"`, w kolejnych rundach `kazanie-2.md` i dalej. Zleć recenzję po prozie (§4) eksportu wobec `szkielet-zatwierdzony.md`, `<TEMP>/konspekt-5w5.md` i źródeł.
3. Przeczytaj całe kazanie w zakładce w tempie mówienia (`document_view`) i sprawdź układ i style z §3 standardu. Skreśl zdania, które tylko zapowiadają, powtarzają albo tłumaczą oczywistość. Poprawki wprowadzaj kolejnymi programami i powtarzaj kroki 1–2 do `WERDYKT: PRZESZEDŁ`.
4. W raporcie podaj stan źródeł i błędy konspektu 5w5, wynik recenzji, wynik bramki z uzasadnieniem ostrzeżeń i orientacyjny czas wygłoszenia.

W trybie recenzji wykonaj kroki 1–2 bez zmieniania plików. Błędy SER001 (brak szkieletu) i SER007 (brak 5w5) tylko odnotuj. Bez szkieletu recenzja sprawdza źródła i kotwice, bez odtwarzania rzekomego wcześniejszego planu.
