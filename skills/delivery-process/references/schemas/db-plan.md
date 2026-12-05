---
type: db-plan
title: Plan bazy danych <projekt>
version: 0.1.0
status: draft            # draft | review | approved
engine: <np. PostgreSQL 16>
sources: [docs/prd.md, docs/tech-stack.md]
---

# Plan bazy danych

## Kontekst i wymagania
<Jakie dane, wolumeny, wzorce dostępu (odczyt/zapis), wymagania spójności, retencja, RODO.>

## Encje
### <Encja>
- **Opis:** <czym jest>
- **Atrybuty:** <nazwa: typ — ograniczenia>
- **Klucz:** <PK, klucze naturalne>
- **Cykl życia:** <tworzenie, zmiany stanu, usuwanie (soft/hard)>

## Relacje
| Z | Do | Krotność | Opis | Usuwanie (CASCADE/RESTRICT/SET NULL) |
|---|----|----------|------|--------------------------------------|

## Diagram ERD
```mermaid
erDiagram
```

## Reguły integralności
<Ograniczenia unikalności, CHECK, reguły biznesowe egzekwowane w bazie vs w aplikacji.>

## Indeksy i wydajność
| Tabela | Indeks | Zapytanie, które obsługuje |
|--------|--------|----------------------------|

## Bezpieczeństwo i prywatność
<Dane osobowe, szyfrowanie, RLS/uprawnienia, audyt, retencja.>

## Strategia migracji
<Narzędzie migracji, konwencje nazw, zasady zmian wstecznie zgodnych, dane początkowe (seed).>

## Decyzje projektowe
- <decyzja> — <uzasadnienie / alternatywy>

## Otwarte pytania
- [ ] <pytanie>
