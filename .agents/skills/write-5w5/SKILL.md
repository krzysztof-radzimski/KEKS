---
name: write-5w5
description: "Tworzy lub poprawia pięciominutówkę 5w5, czyli polski konspekt studium fragmentu Biblii albo całej księgi w DOCX. Prowadzi od źródeł z Bible.json i Logos przez zatwierdzony szkielet w Markdown do wypełnionego wzoru DOCX z kontrolą jakości. Używaj do nowego 5w5 i do korekty istniejącego."
---

# Pięciominutówka 5w5

Przeczytaj w całości `tools/styl_5w5.md`. Pracuj z katalogu głównego repozytorium. Ustal tryb:

- **nowe 5w5**: konspekt DOCX fragmentu jeszcze nie istnieje;
- **korekta**: konspekt istnieje, a zmieniasz tylko zakres polecenia;
- **korekta punktowa**: korekta, która nie zmienia Struktury, GMF ani ORPS. Pomija kroki 2.1, 2.4 i 2.5 i nie zmienia wyciągu, chyba że poprawka wymaga nowego materiału.

Zakres to fragment albo cała księga. W 5w5 całej księgi `<FRAGMENT>` jest samym skrótem księgi, np. `5w5/2Tm/2Tm`. Stosuj §2 „5w5 całej księgi” standardu. W Kontekście wyjaśnij, w jakich okolicznościach i po co powstała księga. Nie omawiaj w tym wierszu jej treści, toku argumentacji ani nauczania.

## 1. Źródła

1. Przygotuj albo sprawdź `Bible.md` i `Commentary.md` według `$extract-5w5-sources`. Dalej przechodzisz po kodzie 0 bramki źródłowej i tylko wtedy, gdy komentarze wystarczają do rzetelnej interpretacji.
2. Przy korekcie zapisz stan bazowy: `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" > "<TEMP>/baza-qa.txt"` (kod 1 jest tu dopuszczalny) i `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --export-outline "<TEMP>/baza.md"`. Błąd spoza zamówionego zakresu poprawiasz tylko za zgodą użytkownika.

## 2. Szkielet

1. Zacznij od Struktury, bo z niej wynikają GMF i ORPS. Z `Commentary.md` wypisz podziały komentarzy jako notatki `PODZIAŁ` (§1 standardu), porównaj je i sprawdź granice części w `Bible.md`. Dopiero potem pisz zdania punktów. Gotowe ujęcia przesłania i celu z komentarzy, np. `Big Idea` w Teach the Text, `Message` w Logos Research Commentaries albo `Occasion and Purpose` w Life Application, są kandydatami do sprawdzenia, a nie gotowym GMF ani ORPS. `Place within the Canon` z Logos Research Commentaries podsuwa tropy do Teologii biblijnej, które czytasz z kontekstem w `Bible.json`.
2. Zapisz `<TEMP>/szkielet.md` według §1 standardu, a przy korekcie zacznij od kopii `baza.md`. Po każdej sekcji odpowiedz na pytania samokontroli z §6. W 5w5 całej księgi przeczytaj w `Bible.md` całą księgę, gdy ma do około 300 wersetów. W dłuższej czytaj początek i zakończenie, okolice granic bloków z zarysów oraz teksty programowe wskazane przez komentarze.
3. Uruchom `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --phase outline --document "<TEMP>/szkielet.md"`.
4. Wykonaj test rozpoznawalności GMF (§2, „Główne przesłanie”). Porównane teksty zapisz w notatkach roboczych.
5. Zleć recenzję szkieletu (§7).

Do DOCX przechodzisz, gdy szkielet obejmuje cały fragment albo całą księgę, GMF przechodzi test, a recenzja zwraca `WERDYKT: PRZESZEDŁ`. Zatwierdzony szkielet skopiuj jako `<TEMP>/szkielet-zatwierdzony.md`.

## 3. Konspekt DOCX

1. Nowe 5w5: `cp -n tools/5w5.docx "5w5/<SKRÓT>/<FRAGMENT>/<FRAGMENT> - 5w5.docx"`. Korekta: pracuj na istniejącym pliku.
2. Otwórz plik przez `document_open`. Nowe 5w5 wypełnij jednym programem `document_program`, który przenosi ze szkieletu punkty oraz pola GMF i ORPS, bez notatek `>`. Wiersze tabeli mają indeksy 0–5 w kolejności z §4 standardu:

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
   fill(0, ["Autor, czas, adresaci i ton.", "Bliższy kontekst fragmentu."]);
   boldLead(fill(1, ["ww. 1–2 – Paweł zobowiązuje Tymoteusza…"]));
   t.cell(2, 1).paragraphs[0].setText("GMF.");
   t.cell(3, 1).paragraphs[0].setText("ORPS.");
   boldLead(fill(4, ["Lb 28:7 – …", "Ps 7:12 – …"]));
   fill(5, ["Pytanie?", "Pytanie?"]);
   ```

   W 5w5 całej księgi tytuł ma pełną nazwę księgi (§4 standardu), np. `doc.paragraphs[0].setText("Konspekt studium biblijnego – Drugi List św. Pawła do Tymoteusza")`, a punkty Struktury zaczynają się od zakresu z rozdziałami, np. `boldLead(fill(1, ["1:1–2:13 – Paweł…"]))`.

   Przy korekcie zmieniaj tylko zatwierdzone akapity. Istniejący punkt zmienia `p.setText(tekst, { bold: false })`, a w Strukturze i Teologii biblijnej po nim `boldLead([p])`. Nowy punkt dodaje `insertAfter` z listą i formatem sąsiada jak w `fill`, w tych samych wierszach też z `boldLead`. Punkt usuwa `p.remove()`.
3. Uruchom `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>"`. Opcji `--allow-long` użyj tylko w przypadku opisanym w §3 standardu. W korekcie bramka przechodzi także wtedy, gdy zostały wyłącznie błędy ze stanu bazowego, które użytkownik kazał zostawić.
4. Wyeksportuj konspekt: `python3 tools/qa_5w5.py "5w5/<SKRÓT>/<FRAGMENT>" --export-outline "<TEMP>/konspekt-1.md"`, w kolejnych rundach `konspekt-2.md` i dalej. Zleć przegląd dryfu (§7) eksportu wobec `szkielet-zatwierdzony.md`, a przy korekcie także wobec `baza.md`.
5. Uzasadnione poprawki wprowadź kolejnym programem i powtarzaj kroki 3–4 do `WERDYKT: PRZESZEDŁ`.
6. Przeczytaj cały konspekt w zakładce (`document_view`). Sprawdź spójność argumentu, powtórzenia, naturalność polszczyzny oraz wygląd z §4 standardu: listy, pogrubienia i brak pustych punktów.

## Raport

Podaj:

- zmienione pliki i wyniki bramek z uzasadnieniem pozostawionych ostrzeżeń;
- liczbę słów;
- najważniejsze rozstrzygnięcia interpretacyjne ze stanowiskami komentarzy;
- pytania do Study Assistant z trybem i linkami do rozmów;
- każdą kwestię, której źródła nie pozwoliły rozstrzygnąć.
