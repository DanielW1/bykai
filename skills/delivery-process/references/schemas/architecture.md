---
type: architecture
title: Architektura <projekt>
version: 0.1.0
status: draft            # draft | approved
scope: ["**"]
---

# Architektura <projekt>

## Styl architektury
<np. modularny monolit z architekturą heksagonalną w modułach; uzasadnienie i ADR.>

## Moduły i granice
| Moduł | Odpowiedzialność | Lokalizacja | Publiczne API |
|-------|------------------|-------------|---------------|

## Warstwy i reguły zależności
<Warstwy, dozwolone kierunki importów, jak to jest egzekwowane (np. reguły lintera, testy architektury).>

## Przepływy i integracje
<Kluczowe przepływy (diagram mermaid), komunikacja między modułami (wywołania, zdarzenia), usługi zewnętrzne.>

## Dane
<Gdzie i jak moduły przechowują dane, właścicielstwo danych, odwołanie do docs/database/.>

## Zagadnienia przekrojowe
<Uwierzytelnianie i autoryzacja, konfiguracja, logowanie, obsługa błędów, transakcje, cache.>

## Odstępstwa od zasad domyślnych
<Gdzie projekt świadomie odchodzi od engineering-principles i dlaczego. "Brak", jeśli nie ma.>

## Decyzje
| ADR | Decyzja | Status |
|-----|---------|--------|
