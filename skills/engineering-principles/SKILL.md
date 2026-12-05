---
name: engineering-principles
description: Zasady implementacji i architektury obowiązujące w projektach bykai — struktura modułów, granice warstw, obsługa błędów, bezpieczeństwo, konfiguracja, logowanie, zależności, styl kodu i decyzje architektoniczne (ADR). Używaj przy projektowaniu rozwiązania, planowaniu implementacji, pisaniu kodu i przeglądzie kodu.
---

# Zasady implementacji i architektury

Zasady **domyślne i niezależne od technologii**. Konkretną architekturę i konwencje danej technologii definiuje projekt w `docs/architecture.md` i `docs/standards/*.md` (skill `project-standards`) — te dokumenty, ADR i AGENTS.md mają pierwszeństwo. Odstępstwo od zasady w nowym kodzie wymaga uzasadnienia w planie (sekcja „Podejście”) lub ADR.

## Architektura

1. **Modularność według domeny, nie warstw technicznych.** Kod grupujemy w moduły odpowiadające obszarom biznesowym (`orders/`, `billing/`), a wewnątrz modułu dzielimy na warstwy. Domyślny styl: modularny monolit; mikroserwisy tylko z ADR.
2. **Zależności skierowane do domeny** (architektura heksagonalna / clean):
   - `domain` — encje, value objects, reguły biznesowe; zero zależności od frameworków, I/O, bazy.
   - `application` — przypadki użycia (orkiestracja), porty (interfejsy) do świata zewnętrznego.
   - `infrastructure` — adaptery: baza, HTTP klienci, kolejki, system plików.
   - `interface` / `api` — kontrolery, CLI, UI; mapowanie DTO ↔ model aplikacji.
   Warstwa wewnętrzna nigdy nie importuje zewnętrznej.
3. **Publiczne API modułu jest jawne** (np. `index.ts`, `__init__.py`, pakiet `api`). Inne moduły nie sięgają do wnętrza modułu. Kontrakty z planu implementacji to właśnie te publiczne API.
4. **Kontrakt przed implementacją.** Najpierw sygnatury, typy, schematy (OpenAPI/JSON Schema/typy), potem implementacja. Kontrakty są stabilne; zmiana kontraktu to zmiana planu.
5. **Proste > sprytne.** YAGNI: nie budujemy abstrakcji „na zapas”. Abstrakcję wprowadzamy przy drugim–trzecim powtórzeniu albo przy granicy I/O (port), żeby umożliwić testowanie.
6. **Decyzje architektoniczne zapisujemy jako ADR** (`docs/adr/ADR-NNN-<slug>.md`: Kontekst, Decyzja, Konsekwencje, Alternatywy, Status). ADR jest wymagany, gdy decyzja: wprowadza nową technologię/zależność istotną, zmienia granice modułów, jest trudna do odwrócenia.

## Implementacja

1. **Czytelność:** nazwy z języka domeny (słownik ze SPEC), funkcje robiące jedną rzecz, brak „magicznych liczb” (stałe nazwane, reguły BR jako nazwane stałe/funkcje z komentarzem `BR-NNN`).
2. **Niemutowalność domyślnie**, efekty uboczne na brzegach (w adapterach), czysta logika w domenie.
3. **Walidacja na granicy systemu** (API, CLI, import danych) — wewnątrz zakładamy poprawne typy. Używaj schematów (zod, pydantic, itp.) zamiast ręcznych `if`.
4. **Obsługa błędów:**
   - błędy domenowe są jawne i typowane (klasy błędów / Result), nazwane językiem domeny,
   - nie połykamy wyjątków; `catch` tylko tam, gdzie umiemy coś zrobić lub dodajemy kontekst,
   - błędy techniczne mapujemy na odpowiedzi API w jednym miejscu (middleware/handler),
   - komunikaty dla użytkownika bez szczegółów technicznych; szczegóły w logach.
5. **Bezpieczeństwo (zawsze):**
   - żadnych sekretów w kodzie i repozytorium — konfiguracja przez zmienne środowiskowe / secret manager, plik `.env.example` bez wartości,
   - zapytania parametryzowane (brak sklejania SQL), escaping wyjścia w UI,
   - autoryzacja sprawdzana po stronie serwera dla każdego zasobu (deny by default),
   - hasła: argon2id/bcrypt; tokeny: krótkożyjące, porównania w stałym czasie,
   - zależności z zaufanych źródeł, przypięte wersje (lockfile), bez nieużywanych pakietów,
   - dane osobowe minimalizowane i nielogowane.
6. **Konfiguracja:** 12-factor; walidowana przy starcie (fail fast), jedna warstwa dostępu do konfiguracji.
7. **Logowanie i obserwowalność:** logi strukturalne (JSON) z poziomami, identyfikator korelacji żądania, bez danych wrażliwych. Kluczowe operacje biznesowe logowane na poziomie `info`, błędy z kontekstem.
8. **Persistencja:** zmiany schematu wyłącznie przez migracje (wersjonowane, w repo, wsteczne-kompatybilne gdy to możliwe: expand → migrate → contract). Transakcje na granicy przypadku użycia.
9. **Wydajność:** najpierw poprawność i prostota; optymalizujemy tylko z pomiarem lub wymaganiem NFR. Unikamy N+1, paginujemy listy, indeksy zgodne z db-plan.
10. **Zależności zewnętrzne:** nowa biblioteka wymaga uzasadnienia (utrzymanie, licencja, rozmiar, bezpieczeństwo). Opakowujemy je adapterem, jeśli są w rdzeniu logiki.
11. **Kod martwy i TODO:** nie zostawiamy zakomentowanego kodu. `TODO` tylko z odwołaniem do zadania (`TODO(TASK-012): ...`).
12. **Komentarze** wyjaśniają „dlaczego”, nie „co”. Publiczne API ma dokumentację (docstring/JSDoc) z odwołaniem do FR/BR, jeśli wynika z reguły biznesowej.

## Spójność z projektem

- Zanim napiszesz nowy kod, znajdź 1–2 podobne miejsca w projekcie i naśladuj ich wzorce (nazewnictwo, struktura, obsługa błędów, testy).
- Formatter i linter projektu są nadrzędne wobec preferencji agenta.
- Nie refaktoruj „przy okazji” kodu spoza zakresu zadania — zgłoś to jako propozycję nowego zadania.

## Lista kontrolna przeglądu architektury (dla planu i review)

- [ ] Kierunek zależności zgodny z warstwami; domena bez importów infrastruktury
- [ ] Publiczne API modułu jawne i zgodne z kontraktami z planu
- [ ] Walidacja wejścia na granicy; błędy domenowe typowane
- [ ] Brak sekretów, SQL parametryzowany, autoryzacja na serwerze
- [ ] Zmiany schematu przez migracje
- [ ] Nowe zależności uzasadnione; decyzje istotne mają ADR
- [ ] Kod zgodny z istniejącymi wzorcami projektu
