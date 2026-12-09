---
name: write-sermon
description: "Przygotowuje po polsku szkielet lub tekst kazania ekspozycyjnego metodą KEKS. Korzysta z EIB i Logos, prowadzi recenzję planu i prozy. Używaj przy tworzeniu, dopracowywaniu lub recenzji kazania na wskazaną perykopę."
---

# Przygotowanie kazania ekspozycyjnego KEKS

Przeczytaj [reguły projektu](../../../AGENTS.md) i [standard KEKS](../../../tools/keks_zasady.md). Ustal perykopę i zakres zamówienia. Gdy brak perykopy i nie wynika ona z kontekstu, poproś o odnośnik. Dla samego szkieletu oddaj sprawdzony plan. Dla pełnego kazania doprowadź także prozę do kontroli końcowej. Przy recenzji istniejącego tekstu wykonaj ocenę w zakresie polecenia. Przed redakcją przeczytaj zastany tekst i diff. Zachowuj ręczne poprawki oraz istniejące rozstrzygnięcia.

## 1. Źródła

Użyj [procedury źródłowej](../extract-5w5-sources/SKILL.md) z `--output-root kazania`. Pracuj w `kazania/<SKRÓT>/<SKRÓT rozdział,zakres>/`, korzystając z odnośnika znormalizowanego przez ekstraktor. Możesz wykorzystać istniejący wyciąg z Logos dla tego samego zakresu po sprawdzeniu jego metryki, treści i wystarczalności do nowego zadania. Zachowaj jego pochodzenie w lokalnym `Commentary.md`. Przy potrzebie uzupełnienia sprawdź właściwą sekcję w Logos.

```bash
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase sources
```

Wynik mechaniczny uzupełnij sprawdzeniem, czy komentarz rzeczywiście pokrywa fragment i uzasadnia ważne rozstrzygnięcia. Wyjaśnij dokładnie ewentualny brak źródła.

## 2. Szkielet i recenzja R0

Zapisz `szkielet.md` według sekcji 1–2 standardu KEKS. Pokaż, jak z ruchu tekstu wynikają jego główne przesłanie i oczekiwana reakcja pierwszych odbiorców. Zapisz osobno główną myśl kazania i planowaną odpowiedź dzisiejszych słuchaczy. Powiąż części wykładu, drogę do Chrystusa i zastosowanie z tą samą myślą.

```bash
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase outline
```

Zleć drugiemu agentowi odczytową recenzję R0 według sekcji 4 standardu. Daj mu szkielet i lokalne źródła. Recenzent zwraca werdykt i uzasadnione uwagi do sesji głównej. Decyzje użytkownika zostają w sesji głównej. Recenzent nie używa pulpitu ani `ask_user`. Przy braku delegowania wykonaj osobny przebieg recenzji i podaj to ograniczenie. Rozstrzygnij uwagi przed pisaniem, zachowaj sprawdzony plan do porównania z prozą.

Przy pełnym zleceniu przejdź do prozy po pomyślnej recenzji R0. Gdy użytkownik zastrzegł dla siebie akceptację planu, pokaż go i zaczekaj na tę decyzję. Werdykt recenzji opisuje jakość planu.

## 3. Proza i kontrola końcowa

Napisz `Kazanie.md` według sekcji 3 standardu. Sprawdź każdy cytat. Każde nowe istotne twierdzenie umocuj w źródłach i dopisz jego podstawę do rejestru tez. Zmiana głównej myśli lub przebiegu wykładu wymaga powrotu do szkieletu i recenzji R0.

```bash
python3 tools/qa_sermon.py "kazania/Jo/Jo 3,1-10" --phase final
```

Zleć odczytową recenzję gotowej prozy wobec planu i źródeł według sekcji 4. Przy braku drugiego agenta wykonaj oddzielny przegląd i opisz to w raporcie. Przeczytaj gotowe kazanie od początku do końca w tempie mówienia. Wprowadź uzasadnione poprawki i ponów odpowiednie kontrole. Raportuj stan źródeł, wynik recenzji, wynik mechaniczny i orientacyjny czas. Jeśli starszy tekst nie ma szkieletu, przy samej recenzji sprawdź źródła i kotwice bez odtwarzania rzekomo wcześniejszego planu.
