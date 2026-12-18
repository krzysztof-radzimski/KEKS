---
name: write-5w5
description: "Tworzy lub poprawia pięciominutówkę 5w5, czyli polski konspekt studium fragmentu Biblii albo całej księgi w DOCX. Prowadzi od źródeł z Bible.json i Logos przez zatwierdzony szkielet w Markdown do wypełnionego wzoru DOCX z kontrolą jakości. Używaj do nowego 5w5 i do korekty istniejącego."
---

# Pięciominutówka 5w5

Przeczytaj `AGENTS.md`, `tools/keks_method.md` oraz `tools/styl_5w5.md`. Pracuj z katalogu głównego repozytorium. Ustal zakres i wybierz jedną z dróg.

- **Nowe 5w5 lub korekta merytoryczna** obejmuje kroki 1–3. Przy korekcie zachowaj tekst poza zamówionym zakresem. Zmiana sensu, tonu, układu części, GMF, ORPS albo podstawy zastosowania wymaga ponownego sprawdzenia powiązanych wierszy.
- **Korekta punktowa** dotyczy np. literówki lub pogrubienia bez wpływu na sens. Zapisz stan bazowy z kroku 1.1, sprawdź potrzebne źródło, potem przejdź wprost do kroku 3. Zamiast zatwierdzonego szkieletu porównaj eksport po poprawce z bazą oraz poleceniem. Zleć recenzję różnicy. Nie twórz na nowo notatek, nie uzupełniaj wyciągu i nie powtarzaj całej egzegezy.

## 1. Podstawa

1. Przy korekcie najpierw uruchom `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>"` i zachowaj wynik w `<TEMP>`. Błędy bazowe odnotuj. Wyeksportuj stan wyjściowy przez `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --export-outline "<TEMP>/baza.md"`. Dla dawnego materiału bez deklaracji Priority możesz dodatkowo przeprowadzić diagnozę z `--archive-review`. Za każdym razem porównuj wyniki tego samego trybu.
2. Przygotuj lub sprawdź `Bible.md` i `Commentary.md` według `$extract-5w5-sources`. Zachowaj pierwsze obserwacje z lektury przed komentarzami. Dalej przejdź po kodzie 0 bramki źródeł i sprawdzeniu, że wyciąg wystarcza do rzetelnej interpretacji.

## 2. Od lektury do szkieletu

W obu rodzajach 5w5 stosuj zasadę doboru informacji z §2 standardu we wszystkich sześciu wierszach. Zacznij od faktów z tekstu biblijnego. W notatkach odróżnij je od własnych wniosków i uzupełnień ze sprawdzonych komentarzy w Logos. Do konspektu przenieś tylko to, co pomaga zrozumieć tekst lub jego zastosowanie.

1. **Perykopa.** Przeczytaj ją z sąsiedztwem. Sprawdź granice, gatunek wewnątrz księgi i wpływ sytuacji adresatów. Odkryj, jak autor prowadzi od pierwszych do ostatnich słów.

   **Cała księga.** Użyj samego skrótu, np. `5w5/2Tm/2Tm`. Upewnij się, że notatki z lektury obejmują całą księgę. Sprawdź związki i różnice między blokami.

   Zanim ułożysz Kontekst, odtwórz własnymi słowami sytuację pierwszych odbiorców. Dlaczego właśnie im i właśnie wtedy potrzebne było to pismo? Sprawdź w Biblii i wyciągach z Logos, co wydarzyło się wcześniej, co się zmieniło i na ile pewna jest kolejność wydarzeń. Przy liście pokaż od początku, co łączy autora z adresatami i jakim tonem do nich pisze. Wyjaśnij, co skłoniło go do napisania tego listu i co chciał osiągnąć (§2 standardu).
2. **Struktura perykopy i księgi.** Zestaw własny podział z komentarzami. W notatkach uzasadnij granice i związki między częściami. Przy każdym zakresie zapisz, co autor w nim przekazuje, najlepiej w jednym zdaniu, najwyżej w dwóch (§2 standardu). Przeczytaj punkty razem. Jeśli wymagają dopowiadania historii, pytań do słuchaczy lub wyliczania szczegółów, wróć do sensu danego fragmentu.

   W notatkach rozpoznaj ton tekstu i zamierzony nastrój. W konspekcie opisuj uczucia tylko wtedy, gdy mają podstawę w tekście i widać, co wyjaśniają. Przy całej księdze ustal, co autor chce przekazać i czemu służą jego argumenty. Sformułuj roboczo GMF i ORPS, każde w jednym zdaniu.

   **Teologia biblijna i Zastosowanie.** Przed doborem odnośników wróć do celu pisma i najważniejszych wątków Struktury. Sprawdź w `Bible.json` kontekst każdego powiązania i wyjaśnij, co wnosi do odczytania badanego tekstu w świetle dzieła Chrystusa. Po tej rewizji i sprawdzeniu przekonań wróć do GMF i ORPS. Sprawdź swoistość GMF i adresata ORPS.

   Przy całej księdze sprawdź związek GMF ze Strukturą w obie strony (§2 standardu). W notatce do Struktury uzasadnij wybór w świetle najtrudniejszej części i wersetu, który mógłby podważyć wniosek. Przeczytaj samą GMF, potem zestaw ją z ORPS. Czy wiadomo, dlaczego właśnie tak mieli odpowiedzieć pierwsi odbiorcy?

   Dopiero wtedy ułóż zastosowania. Gdy tekst prowadzi do różnych odpowiedzi, pokaż je w konkretnych sytuacjach. W notatkach uzasadnij dobór powiązań i zastosowań (§2 standardu). Skracając do pięciu minut, sprawdź, czy jeden przykład nie przesłonił innych ważnych wątków.
3. Zapisz `<TEMP>/szkielet.md` według §1–3 standardu, przy korekcie wychodząc od kopii bazy. Przeczytaj same punkty i oba zdania syntetyczne. Usuń powtórzenia i zdania budujące jedynie nastrój. Własne pytania do słuchaczy i apele zastąp informacją, jaka odpowiedź wynika z tekstu i w jakiej sytuacji. Uruchom `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --phase outline --document "<TEMP>/szkielet.md"`. Eksport bez notatek można osobno zdiagnozować z `--archive-review`.
4. Po kodzie 0 zleć recenzję (§5), przekazując również notatki z obu rewizji, a dla księgi z lektury wszystkich partii. **W obu recenzjach całej księgi** udostępnij osobno w `<TEMP>` punkty Kontekstu, punkty Struktury i samą GMF z ocenianej wersji. Nie podpowiadaj wniosku w zleceniu. Recenzent najpierw odtwarza sytuację z samego Kontekstu, następnie przesłanie z tekstu biblijnego i Struktury. Dopiero wtedy porównuje je z GMF i czyta resztę materiału. Popraw uzasadnione problemy i powtórz kontrolę. Po `WERDYKT: PRZESZEDŁ` zachowaj kopię jako `<TEMP>/szkielet-zatwierdzony.md`.

## 3. Konspekt DOCX

1. Nowe 5w5: `cp -n tools/5w5.docx "5w5/<SKRÓT>/<FRAGMENT>/<FRAGMENT> - 5w5.docx"`. Korekta: pracuj na istniejącym pliku.
2. Otwórz plik przez `document_open`. Nowe 5w5 wypełnij jednym programem `document_program`, który przenosi ze szkieletu punkty oraz pola GMF i ORPS, bez notatek `>`. Wiersze tabeli mają indeksy 0–5 w kolejności z §4 standardu. Poniżej przykład techniczny. Podstaw zatwierdzone treści i rzeczywistą liczbę punktów.

   ```js
   const t = doc.tables[0];
   function fill(row, items) {
     const first = t.cell(row, 1).paragraphs[0];
     const info = first.info;
     const look = { indentLeft: info.indentLeft, hanging: info.hanging };
     ["spaceBefore", "spaceAfter", "lineSpacing"].forEach(function (key) {
       if (info[key] !== null) look[key] = info[key];
     });
     first.setText(items[0]);
     const added = [first];
     for (let i = 1; i < items.length; i++) {
       added.push(added[i - 1].insertAfter({ text: items[i], list: "bullet", format: look }));
     }
     return added;
   }
   function boldLead(paragraphs) {
     paragraphs.forEach(function (p) {
       const end = p.text.search(/ [–\u2014] /);
       if (end > 0) p.font({ bold: true }, { from: 0, to: end });
     });
   }
   doc.paragraphs[0].setText("Konspekt studium biblijnego – 2Tm 4:1–8");
   fill(0, ["[[Okoliczności i ton]]", "[[Bliższy kontekst fragmentu]]"]);
   boldLead(fill(1, ["ww. 1–5 – [[Myśl części]]", "ww. 6–8 – [[Jak rozwija się myśl]]"]));
   t.cell(2, 1).paragraphs[0].setText("[[GMF]]");
   t.cell(3, 1).paragraphs[0].setText("[[ORPS]]");
   boldLead(fill(4, ["[[Odnośnik]] – [[Objaśnienie związku]]"]));
   fill(5, ["[[Zastosowanie wynikające z ORPS]]", "[[Inna odpowiedź uzasadniona tekstem]]"]);
   ```

   W 5w5 całej księgi zastąp cały tytuł wzoru samą pełną nazwą księgi z pola `bname` w `Bible.json` (§4 standardu), np. `doc.paragraphs[0].setText("Drugi List św. Pawła do Koryntian")`. W każdym punkcie Struktury podaj zakres z rozdziałami, np. `1:1–2:13 – [[Myśl części]]`. Lista ma objąć całą księgę.

   Przy korekcie zmieniaj tylko zatwierdzone akapity. Istniejący punkt zmienia `p.setText(text, { bold: false })`, a w Strukturze i Teologii biblijnej po nim `boldLead([p])`. Nowy punkt dodaje `insertAfter` z listą i formatem sąsiada jak w `fill`, w tych samych wierszach też z `boldLead`. Punkt usuwa `p.remove()`.
3. Uruchom `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>"`. Przy korekcie oddziel błędy zastane od nowych. Nie zmieniaj innych miejsc bez polecenia. Jeśli pozostały błędy, podaj je, a pełną kontrolę oznacz jako niezaliczoną.
4. Wyeksportuj konspekt przez `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --export-outline "<TEMP>/konspekt-1.md"`. W kolejnych rundach używaj nowych nazw. Zleć recenzję eksportu według §5 wobec zatwierdzonego szkieletu, a przy korekcie również wobec bazy. Przy korekcie punktowej obowiązuje skrócony zakres opisany na początku.
5. Uzasadnione poprawki wprowadź kolejnym programem, powtórz kroki 3–4 i stosuj reguły recenzji z `AGENTS.md`.
6. Przeczytaj cały konspekt w zakładce (`document_view`). Sprawdź, czy bez notatek widać, co wynika z tekstu, a co jest przypuszczeniem lub przykładem. Oceń spójność argumentu i naturalność polszczyzny. Sprawdź listy, pogrubienia i brak pustych punktów (§4 standardu).

## Raport

Wymień zmienione pliki, podaj wyniki kontroli i uzasadnij pozostawione ostrzeżenia. Przy pełnym opracowaniu podaj liczbę słów i oceń, czy da się je przedstawić w pięć minut.

Przy pracy nad treścią przedstaw najważniejsze rozstrzygnięcia, racje obu rewizji i stanowiska komentarzy. Wymień faktycznie zadane pytania do Study Assistant z trybem i linkami do rozmów. Wskaż sprawy, których źródła nie pozwoliły rozstrzygnąć.
