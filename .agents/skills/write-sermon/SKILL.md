---
name: write-sermon
description: "Przygotowuje po polsku szkielet lub tekst kazania ekspozycyjnego metodą KEKS. Korzysta z EIB i Logos, prowadzi recenzję planu i prozy. Używaj przy tworzeniu, dopracowywaniu lub recenzji kazania na wskazaną perykopę."
---

# Przygotowanie kazania ekspozycyjnego KEKS

Przeczytaj [reguły projektu](../../../AGENTS.md) i [standard KEKS](../../../tools/keks_zasady.md). Ustal perykopę i zakres zamówienia. Gdy brak perykopy i nie wynika ona z kontekstu, poproś o odnośnik. Dla samego szkieletu oddaj sprawdzony plan. Dla pełnego kazania doprowadź także prozę do kontroli końcowej. Przy recenzji istniejącego tekstu wykonaj ocenę w zakresie polecenia. Przed redakcją przeczytaj zastany tekst i diff. Zachowuj ręczne poprawki oraz istniejące rozstrzygnięcia.

## 1. Źródła

Użyj [procedury źródłowej](../extract-5w5-sources/SKILL.md) z `--output-root kazania`. Pracuj w `kazania/<SKRÓT>/<SKRÓT rozdział,zakres>/`, korzystając z odnośnika znormalizowanego przez ekstraktor. Oprzyj się na kilku komentarzach z serii, którym użytkownik nadał priorytet w Logos, według reguły 2 w `AGENTS.md`. Otwórz Passage Guide i na karcie Priority weź od góry co najmniej trzy komentarze obejmujące perykopę, jeśli biblioteka je zawiera. Pytania trudne lub sporne zadaj w Study Assistant w trybie Research i sprawdź jego tropy w otwartych komentarzach. Możesz wykorzystać istniejący wyciąg z Logos dla tego samego zakresu po sprawdzeniu jego metryki, treści i wystarczalności do nowego zadania. Zachowaj jego pochodzenie w lokalnym `Commentary.md`. Przy potrzebie uzupełnienia sprawdź właściwe sekcje w Logos.

```bash
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase sources
```

Wynik mechaniczny uzupełnij sprawdzeniem, czy komentarze rzeczywiście pokrywają fragment i uzasadniają ważne rozstrzygnięcia. Wyjaśnij dokładnie ewentualny brak źródła.

## 2. Szkielet i recenzja R0

Zapisz `szkielet.md` według sekcji 1–2 standardu KEKS. Pokaż, jak z ruchu tekstu wynikają jego główne przesłanie i oczekiwana reakcja pierwszych odbiorców. Zapisz osobno główną myśl kazania i planowaną odpowiedź dzisiejszych słuchaczy. Powiąż części kazania, drogę do Chrystusa i zastosowanie z tą samą myślą. Przy ważnych tezach podaj komentarze z sekcją, a przy rozbieżnościach — stanowiska i rację wyboru. Zapisz też pytania zadane w Study Assistant, tryb, zakres i link do rozmowy.

```bash
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase outline
```

Zleć drugiemu agentowi odczytową recenzję R0 według sekcji 4 standardu. Daj mu szkielet i lokalne źródła. Recenzent zwraca werdykt i uzasadnione uwagi do sesji głównej. Decyzje użytkownika zostają w sesji głównej. Recenzent nie używa pulpitu ani `ask_user`. Przy braku delegowania wykonaj osobny przebieg recenzji i podaj to ograniczenie. Rozstrzygnij uwagi przed pisaniem, zachowaj sprawdzony plan do porównania z prozą.

Przy pełnym zleceniu przejdź do prozy po pomyślnej recenzji R0. Gdy użytkownik zastrzegł dla siebie akceptację planu, pokaż go i zaczekaj na tę decyzję. Werdykt recenzji opisuje jakość planu.

## 3. Proza i kontrola końcowa

Napisz `Kazanie.md` według sekcji 3 standardu. To kazanie, nie wykład: nie wymieniaj w nim komentatorów ani tytułów komentarzy i nie powołuj się na „komentatorów”. Wnioski z komentarzy podaj jako objaśnienie tekstu, a źródła zostaw w szkielecie i wyciągu. Pisz z powagą tekstu, do dorosłych słuchaczy. Wstęp od pierwszego zdania wprowadza w sprawę perykopy i pytaniami budzi głód tekstu. Nie streszczaj kazania przed czytaniem. Unikaj wzorców, które standard wymienia w akapicie o rejestrze. Spory i stopnie pewności zostają w szkielecie, a w prozie wystarczy jedno słowo i racja z tekstu. Sprawdź każdy cytat. Każde nowe istotne twierdzenie umocuj w źródłach i dopisz jego podstawę do rejestru tez. Zmiana głównej myśli lub przebiegu kazania wymaga powrotu do szkieletu i recenzji R0.

```bash
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase final
```

Bramka zgłasza błąd `SER004`, gdy proza wymienia autora z preambuły `Commentary.md`, oraz ostrzeżenie `SER005` przy słowach „komentator”, „komentarz”, „egzegeta” i „wykład”. Ostrzeżenie `SER006` wskazuje formułkę na otwarcie, zapowiedzi („zauważcie”, „spójrzmy”), etykiety nad własnymi zdaniami („mój wniosek”) i pytania z gotową odpowiedzią („? Nie.”). Usuń przyczynę albo uzasadnij ostrzeżenie, np. gdy słowo odnosi się do sceny biblijnej. Brak ostrzeżeń nie dowodzi jeszcze siły prozy.

Zleć odczytową recenzję gotowej prozy wobec planu i źródeł według sekcji 4. Recenzent ocenia też siłę i rejestr według sekcji 3 i wskazuje konkretne zdania do poprawy. Przy braku drugiego agenta wykonaj oddzielny przegląd i opisz to w raporcie. Przeczytaj gotowe kazanie od początku do końca w tempie mówienia. Skreśl zdania, które tylko zapowiadają, powtarzają albo tłumaczą oczywistość. Wprowadź uzasadnione poprawki i ponów odpowiednie kontrole. Raportuj stan źródeł, wynik recenzji, wynik mechaniczny i orientacyjny czas. Jeśli starszy tekst nie ma szkieletu, przy samej recenzji sprawdź źródła i kotwice bez odtwarzania rzekomo wcześniejszego planu.
