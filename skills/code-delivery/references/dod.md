# Definition of Done — część ogólna

Obowiązuje każde zadanie. Pozycje nieadekwatne do rodzaju zadania (np. testy dla `docs`) oznacz `n.d.` z uzasadnieniem.

## Funkcjonalność
- [ ] Wszystkie AC wskazane w `task.md` są zrealizowane i każde ma co najmniej jeden przechodzący test (lub zaakceptowaną weryfikację manualną)
- [ ] Reguły biznesowe (BR) i NFR dotyczące zadania są spełnione i zweryfikowane
- [ ] Przypadki brzegowe i błędy z SPEC obsłużone zgodnie ze specyfikacją
- [ ] Wszystkie kryteria z sekcji „Definition of Done” w `plan.md` spełnione

## Testy
- [ ] Testy napisane z kontraktów/specyfikacji przez agenta testowego; implementer nie zmieniał testów (lub zmiany zatwierdzone i opisane)
- [ ] Przy `tdd: required` — testy powstały przed implementacją (faza RED potwierdzona)
- [ ] Przy `e2e: required` — testy e2e scenariuszy ze SPEC istnieją i przechodzą
- [ ] Pełny zestaw testów projektu przechodzi (nie tylko nowe testy)
- [ ] Brak `skip`/`only`/wyłączonych testów; brak niestabilnych testów
- [ ] Pokrycie zmienionego kodu domenowego ≥ próg projektu

## Jakość kodu
- [ ] Lint, formatter i typecheck bez błędów
- [ ] Build przechodzi
- [ ] Zgodność ze standardami projektu z sekcji „Standardy projektu” planu (`docs/architecture.md`, `docs/standards/*`) i z `engineering-principles`
- [ ] Nowy wzorzec, który ma obowiązywać dalej, opisany w odpowiednim standardzie
- [ ] Brak zakomentowanego kodu, debugowych wydruków, TODO bez ID zadania
- [ ] Brak sekretów i danych wrażliwych w kodzie, logach i testach

## Dane i wdrożenie
- [ ] Zmiany schematu przez migracje; migracje odwracalne lub z opisanym planem wycofania
- [ ] Nowa konfiguracja udokumentowana (`.env.example`, README)

## Dokumentacja i dostarczenie
- [ ] README / AGENTS.md / ADR zaktualizowane, jeśli zmieniły się komendy, architektura lub konwencje
- [ ] Status w `task.md` zaktualizowany; macierz śledzenia w SPEC uzupełniona o TASK
- [ ] Commity w formacie Conventional Commits z `Refs: TASK-NNN`
- [ ] PR opisany według szablonu, z wynikiem DoD
