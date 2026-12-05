---
name: testing-strategy
description: Strategia testów bykai — kiedy stosować TDD, a kiedy nie; testy wyprowadzane ze specyfikacji i kontraktów (nie z kodu); izolacja agenta piszącego testy od implementacji; poziomy testów (unit, integration, e2e) i kiedy e2e są obowiązkowe; konwencje nazewnictwa i śledzenia AC w testach. Używaj przy planowaniu testów, pisaniu testów, decyzji o TDD/e2e i ocenie jakości testów.
---

# Strategia testów

Zasady poniżej są niezależne od technologii. Frameworki, lokalizację testów, fixture'y i konwencje określają standardy projektu (`docs/standards/*`, skill `project-standards`) — agent testów zawsze je czyta.

## 1. Testy wynikają ze specyfikacji, nie z kodu

- Źródłem przypadków testowych są: **kryteria akceptacji (AC)**, **reguły biznesowe (BR)**, **wymagania niefunkcjonalne (NFR)** i **przypadki brzegowe** ze SPEC oraz **kontrakty** (sekcja „Kontrakty” planu).
- Test sprawdza **obserwowalne zachowanie przez publiczny kontrakt**: wejście → wyjście / stan widoczny z zewnątrz / zdarzenie / błąd. Nie sprawdza prywatnych metod, kolejności wywołań wewnętrznych ani struktur danych implementacji.
- Mocki tylko na granicach systemu (porty: baza, HTTP, zegar, losowość, kolejki). Preferuj fake'i in-memory implementujące port nad mockami z oczekiwaniami wywołań.
- Każdy test wskazuje, co weryfikuje (`[AC-001.2]`, `covers: SPEC-001/BR-003`).

## 2. Izolacja agenta piszącego testy

Agent `contract-test-writer` (i `e2e-test-writer`) **zna tylko kontrakty**:

| Może czytać | Nie może czytać |
|-------------|-----------------|
| SPEC (AC, BR, NFR, przypadki brzegowe, słownik) | plików implementacji (`src/**` poza kontraktami) |
| `task.md`, sekcje planu: Kontrakty, Strategia testów, Izolacja testów | sekcji planu: Podejście, Kroki implementacji, Pliki do zmiany |
| pliki kontraktów/szkieletów wskazane w planie (sygnatury, typy, schematy) | historii git zmian implementacyjnych |
| istniejące helpery, fixture'y, konfigurację testów, AGENTS.md, `docs/architecture.md`, `docs/standards/*` | |

Egzekwowanie:
1. **Kolejność** — testy powstają *przed* implementacją (faza RED), więc nie ma czego podglądać.
2. **Blokada `.bykai/test-isolation.json`** — orkiestrator (skill `tdd-implementation`) tworzy plik z listą `deny`/`allow` z sekcji „Izolacja testów” planu; hook wtyczki blokuje odczyt zabronionych ścieżek, dopóki plik istnieje. Po fazie testów orkiestrator usuwa plik.
3. **Brief** — orkiestrator przekazuje agentowi tylko ścieżki dozwolone.
4. **Zasada czterech oczu** — `implementer` nie modyfikuje testów. Jeśli uważa test za błędny, zgłasza to z uzasadnieniem odwołującym się do SPEC/kontraktu; decyzję podejmuje orkiestrator, a poprawkę robi `contract-test-writer`.

Jeśli kontrakt jest niewystarczający, by napisać test (np. brak semantyki błędu) — agent testowy **nie zgaduje**: zgłasza lukę, a planista uzupełnia kontrakt.

## 3. Kiedy TDD

| TDD wymagane (`required`) | TDD zalecane (`recommended`) | Bez TDD (`not-applicable`) |
|---------------------------|------------------------------|----------------------------|
| logika domenowa i reguły biznesowe | adaptery infrastruktury (testy integracyjne po kontrakcie portu) | dokumentacja, README, komentarze |
| obliczenia, walidacje, transformacje danych | komponenty UI z logiką (stan, warunki) | konfiguracja, CI, zmiana zależności |
| publiczne API (HTTP, biblioteka, CLI) | migracje danych z transformacją | czysto wizualne zmiany (style, układ) |
| poprawka błędu (najpierw test reprodukujący) | refaktoryzacja bez testów zabezpieczających (najpierw testy charakteryzujące) | scaffolding, generowany kod, spike (kod do wyrzucenia) |
| uprawnienia i bezpieczeństwo | | zmiany nazw/tekstów bez logiki |

Zasada: jeżeli zmiana zawiera **decyzję** (if/obliczenie/regułę), którą da się sformułować jako AC — TDD. `not-applicable` wymaga jednozdaniowego uzasadnienia w `tdd_rationale` planu. Brak TDD nie zwalnia z uruchomienia istniejących testów i lintera.

Cykl TDD: **RED** (test nie przechodzi z właściwego powodu — asercja, nie błąd kompilacji/importu) → **GREEN** (minimalny kod) → **REFACTOR** (bez zmiany zachowania, testy zielone).

## 4. Poziomy testów

| Poziom | Co testuje | Udział | Kto pisze |
|--------|------------|--------|-----------|
| **unit** | domena i przypadki użycia przez publiczne API modułu, porty zastąpione fake'ami | większość | contract-test-writer |
| **integration** | adapter + prawdziwa zależność (baza w kontenerze/testcontainers, HTTP stub), kontrakty API | dla każdego adaptera i endpointu | contract-test-writer |
| **e2e** | pełna ścieżka użytkownika przez działający system (UI/API), czarna skrzynka | kluczowe ścieżki | e2e-test-writer |

### E2E są obowiązkowe (`e2e: required`), gdy spełniony jest co najmniej jeden warunek:
- funkcjonalność realizuje **krytyczną ścieżkę użytkownika** (rejestracja, logowanie, zakup/płatność, główny przepływ produktu),
- przepływ przechodzi przez **≥ 2 moduły lub warstwy** z integracją (UI → API → baza → zewnętrzna usługa),
- dotyczy **pieniędzy, uprawnień, bezpieczeństwa lub utraty danych**,
- SPEC ma priorytet `Must` i definiuje scenariusze w sekcji „Scenariusze end-to-end”.

E2E pisane są ze scenariuszy `E2E-n` specyfikacji, obejmują ścieżkę szczęśliwą + najważniejsze ścieżki błędów, są deterministyczne (kontrolowane dane testowe, brak zależności od kolejności, brak `sleep` — czekanie na warunki), niezależne od siebie.

## 5. Jakość testów

- Struktura **Arrange–Act–Assert** (Given–When–Then), jeden powód niepowodzenia na test.
- Nazwa testu opisuje zachowanie językiem domeny: `odrzuca_zamówienie_gdy_brak_towaru`.
- Testy deterministyczne: kontrolowany czas (fake clock), losowość z ziarnem, brak sieci w unit.
- Testy szybkie: unit < 100 ms każdy; ciężkie zasoby tylko w integration/e2e.
- Testy parametryzowane dla tabel przypadków (wartości graniczne z BR).
- Pokrycie to sygnał, nie cel: wymagane jest **100% pokrycia AC** (każde AC ma test) oraz próg pokrycia linii z konfiguracji projektu dla zmienionego kodu domenowego.
- Zakazane: testy bez asercji, asercje na `toString`/snapshotach struktur wewnętrznych, `skip`/`only` w kodzie dostarczanym, „poprawianie” oczekiwań pod wynik implementacji.

## 6. Macierz AC → test

Strategia testów w planie zawiera tabelę AC/BR/NFR → poziom → kontrakt → plik testu. `quality-gate` weryfikuje ją grepem po identyfikatorach w katalogach testów. AC bez testu = DoD niespełnione (chyba że plan uzasadnia weryfikację manualną i człowiek ją zaakceptował).
