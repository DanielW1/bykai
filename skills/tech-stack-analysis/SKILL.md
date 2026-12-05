---
name: tech-stack-analysis
description: Analiza i wybór stosu technologicznego na podstawie PRD — kryteria ważone, porównanie opcji per warstwa, rekomendacja z uzasadnieniem, architektura wysokopoziomowa, narzędzia jakości i testów, decyzje zapisane jako ADR. Używaj przy wyborze technologii dla nowego projektu, ocenie istniejącego stosu lub decyzji o dodaniu istotnej technologii.
---

# Analiza stosu technologicznego

## Przebieg

1. **Wejście**: `docs/prd.md` (cele, NFR, ograniczenia), ewentualne preferencje i kompetencje zespołu, ograniczenia hostingu/budżetu. Jeśli brakuje — zapytaj (zespół i jego doświadczenie, hosting, budżet, oczekiwany ruch, platformy docelowe).
2. **Kryteria z wagami (1–5)** wyprowadzone z PRD, typowo: dopasowanie do wymagań funkcjonalnych, NFR (wydajność, skalowalność, bezpieczeństwo), kompetencje zespołu, dojrzałość i ekosystem, koszt (licencje, hosting), łatwość testowania (unit + e2e), wsparcie dla agentów AI (popularność, dobra dokumentacja, silne typowanie), czas do MVP, utrzymanie długoterminowe.
3. **Opcje per warstwa** (język/runtime, framework backend, frontend, baza danych, ORM/migracje, autoryzacja, testy unit/integration/e2e, CI/CD, hosting, obserwowalność): 2–3 realne opcje, tabela zalet/wad, ocena ważona. Nie porównuj egzotycznych opcji dla samego porównania.
4. **Weryfikacja faktów**: wersje i status wsparcia (LTS, data końca wsparcia) sprawdź w aktualnych źródłach, jeśli masz dostęp do sieci; w przeciwnym razie oznacz je jako „do weryfikacji”. Nie podawaj wersji z pamięci jako pewnych.
5. **Rekomendacja**: spójny stos (elementy muszą do siebie pasować), architektura wysokopoziomowa (diagram mermaid) zgodna z `engineering-principles`, narzędzia jakości (linter, formatter, typecheck, pokrycie, skan zależności).
6. **ADR** dla każdej kluczowej decyzji (język, framework, baza, styl architektury, hosting): `docs/adr/ADR-NNN-<slug>.md` według [references/adr-template.md](references/adr-template.md).
7. **Zapis**: `docs/tech-stack.md` według schematu [tech-stack](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/tech-stack.md), walidacja, prośba o akceptację.
8. **Następny krok**: `/bykai:docs-init` (README + AGENTS.md z komendami stosu), `/bykai:standards` (architektura i konwencje per technologia), `/bykai:db-plan`.

## Zasady

- Preferuj technologie „nudne” i dojrzałe, chyba że PRD uzasadnia inaczej.
- Mniej elementów > więcej elementów. Każdy dodatkowy element stosu musi mieć powód w PRD.
- Stos musi umożliwiać: testy jednostkowe z izolacją I/O, testy e2e, uruchomienie lokalne jedną komendą, CI.
- Dla istniejącego projektu: nie proponuj wymiany stosu bez wyraźnej prośby — analizuj luki i ryzyka.
