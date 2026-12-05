---
name: database-design
description: Asystent planowania bazy danych i tworzenia schematu — od wymagań (PRD/SPEC) przez model pojęciowy, encje, relacje, reguły integralności, indeksy i bezpieczeństwo (docs/database/db-plan.md), po fizyczny schemat i migracje w wybranym narzędziu (docs/database/schema.md + pliki migracji). Używaj przy projektowaniu nowej bazy, rozbudowie modelu danych lub przeglądzie istniejącego schematu.
---

# Projektowanie bazy danych

Dwa etapy z bramką pomiędzy: **plan** (co i dlaczego — `/bykai:db-plan`) → akceptacja → **schemat** (jak — `/bykai:db-schema`).

## Etap 1: plan bazy (asystent)

Prowadź dialog, partiami po 2–4 pytania. Najpierw przeczytaj `docs/prd.md`, `docs/tech-stack.md`, specyfikacje w `docs/specs/` i — dla istniejącego projektu — aktualne migracje/modele.

1. **Wymagania danych**: jakie byty i fakty system musi pamiętać; wolumeny (teraz / 12 mies.); wzorce dostępu (najczęstsze zapytania, stosunek odczytów do zapisów); wymagania spójności (transakcje, współbieżność); retencja, archiwizacja, usuwanie (RODO: prawo do bycia zapomnianym); multi-tenancy; audyt i historia zmian.
2. **Model pojęciowy**: encje i relacje językiem domeny (słownik ze SPEC). Zidentyfikuj agregaty (co zmienia się razem w jednej transakcji).
3. **Model logiczny**: atrybuty z typami logicznymi i ograniczeniami, klucze (surogatowe vs naturalne — domyślnie surogatowe UUID/bigint + unikalność kluczy naturalnych), krotności, zachowanie przy usuwaniu, normalizacja do 3NF; denormalizacja tylko z uzasadnieniem wydajnościowym.
4. **Decyzje przekrojowe**: soft delete vs. hard delete, `created_at/updated_at` (UTC), wersjonowanie optymistyczne, enumy (typ vs tabela słownikowa), pieniądze (decimal/minor units + waluta, nigdy float), czas (timestamptz), JSON tylko dla danych naprawdę bezschematowych.
5. **Indeksy**: wyprowadź z wzorców dostępu — każdy indeks ma wskazane zapytanie, które obsługuje. Klucze obce zaindeksowane.
6. **Bezpieczeństwo**: klasyfikacja danych (osobowe, wrażliwe), szyfrowanie, uprawnienia (role DB, RLS), maskowanie w środowiskach nieprodukcyjnych.
7. **Strategia migracji**: narzędzie zgodne ze stosem, konwencje nazw, zasada expand → migrate → contract dla zmian na żywym systemie, seed danych.
8. **Zapis**: `docs/database/db-plan.md` według schematu [db-plan](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/db-plan.md) z diagramem ERD (mermaid `erDiagram`), walidacja, prośba o akceptację.

## Etap 2: schemat

Wymaga `db-plan.md` w statusie `approved` (lub wyraźnej zgody człowieka).

1. Wybierz format zgodny ze stosem i projektem: migracje narzędzia (Prisma, Drizzle, Alembic, Flyway, Liquibase, EF Core, Rails, golang-migrate...) albo czysty SQL DDL. Jeśli projekt ma już narzędzie — użyj go.
2. Wygeneruj schemat: tabele, typy, PK/FK z akcjami `ON DELETE`, `NOT NULL`, `UNIQUE`, `CHECK` dla reguł z BR, indeksy z planu, komentarze do tabel/kolumn odwołujące się do encji z planu.
3. Konwencje nazw (domyślnie): tabele w liczbie mnogiej `snake_case`, kolumny `snake_case`, FK `<encja>_id`, indeksy `idx_<tabela>__<kolumny>`, unikalne `uq_...`, check `ck_...`.
4. Migracja początkowa + (opcjonalnie) seed danych deweloperskich. Migracje muszą być odwracalne (down) lub mieć opisany plan wycofania.
5. **Weryfikacja**: jeśli dostępne jest środowisko (Docker/lokalna baza), zastosuj migracje na czystej bazie i wycofaj je; uruchom walidację narzędzia (np. `prisma validate`). Zapisz wynik.
6. **Dokumentacja**: `docs/database/schema.md` — lista tabel z opisem, diagram ERD zgodny z faktycznym schematem, mapowanie encja z planu → tabela, odstępstwa od planu z uzasadnieniem, komendy migracji. Zaktualizuj AGENTS.md (sekcja komend: migracje).

## Lista kontrolna przeglądu schematu

- [ ] Każda encja z planu ma tabelę (lub uzasadnione odstępstwo)
- [ ] FK z jawną akcją przy usuwaniu i indeksem
- [ ] Reguły BR egzekwowane w bazie, gdzie to możliwe (CHECK/UNIQUE)
- [ ] Brak float dla pieniędzy; czas w UTC/timestamptz
- [ ] Indeksy uzasadnione zapytaniami; brak duplikatów
- [ ] Dane osobowe oznaczone; plan retencji
- [ ] Migracje stosują się i wycofują na czystej bazie
