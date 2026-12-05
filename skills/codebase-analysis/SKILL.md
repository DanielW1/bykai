---
name: codebase-analysis
description: Systematyczna analiza istniejącego projektu (brownfield) — stos, struktura, architektura, przepływy danych, model danych, testy, CI/CD, konwencje, dług techniczny i ryzyka — zakończona raportem docs/codebase/analysis.md, który jest podstawą do wygenerowania README i AGENTS.md. Używaj przy wejściu do nieznanego repozytorium, przed pierwszym zadaniem w istniejącym projekcie lub do odświeżenia dokumentacji.
---

# Analiza istniejącego projektu

Zasada: **tylko fakty z dowodem**. Każde stwierdzenie w raporcie ma źródło (`plik:linia`, wynik polecenia). Hipotezy oznaczaj jako hipotezy.

## Przebieg

1. **Inwentaryzacja** (szybki przegląd, bez czytania wszystkiego):
   - pliki manifestów: `package.json`, `pyproject.toml`, `go.mod`, `pom.xml`, `Cargo.toml`, `Gemfile`, `composer.json`, `*.csproj`,
   - konfiguracja: `Dockerfile`, `docker-compose*`, `.env.example`, `Makefile`, `justfile`, CI (`.github/workflows`, `.gitlab-ci.yml`),
   - istniejąca dokumentacja: README, AGENTS.md, CLAUDE.md, `docs/`, ADR, CONTRIBUTING,
   - statystyki: liczba plików per język, największe katalogi (`git ls-files | ...`), aktywność (`git log --since`).
2. **Stos i komendy**: języki, frameworki, wersje, menedżer pakietów; skrypty (install/dev/test/lint/build/migrate). Jeśli to bezpieczne (bez efektów zewnętrznych), uruchom testy i lint, żeby sprawdzić stan.
3. **Struktura i architektura**: punkty wejścia (main, serwer, router), moduły i ich granice, kierunek zależności (importy), wzorce (warstwy, DI, CQRS...). Diagram modułów w mermaid.
4. **Przepływy kluczowe**: prześledź 1–3 najważniejsze ścieżki (np. żądanie HTTP → kontroler → serwis → repozytorium → baza).
5. **Model danych**: ORM/migracje/schematy; encje i relacje; diagram ERD, jeśli możliwy.
6. **Testy**: framework, lokalizacja, rodzaje (unit/integration/e2e), orientacyjne pokrycie, jakość (czy testują zachowanie?), czy przechodzą.
7. **Konwencje**: nazewnictwo, obsługa błędów, walidacja, logowanie, styl commitów (`git log --oneline -30`), strategia gałęzi.
8. **Integracje zewnętrzne** i konfiguracja (zmienne środowiskowe — nazwy, nie wartości).
9. **Dług techniczny i ryzyka**: przestarzałe zależności, brak testów w krytycznych miejscach, TODO/FIXME (zliczenie), martwy kod, problemy bezpieczeństwa (sekrety w repo!), niespójności.
10. **Raport**: `docs/codebase/analysis.md` według [references/analysis-template.md](references/analysis-template.md).
11. **Dokumentacja**: na podstawie raportu skill `project-docs` (tryb B) tworzy/aktualizuje README.md i AGENTS.md, a skill `project-standards` — `docs/architecture.md` i `docs/standards/*` opisujące faktyczne konwencje (per technologia/obszar, z zakresem).

## Wskazówki

- Dla dużych repozytoriów rozdziel pracę: inwentaryzacja → równoległe analizy obszarów (np. agent `codebase-analyst` per moduł) → synteza.
- Nie modyfikuj kodu podczas analizy. Nie uruchamiaj poleceń z efektami zewnętrznymi (deploy, migracje na zdalnej bazie, wysyłka e-maili).
- Znalezione sekrety: nie kopiuj wartości do raportu — wskaż plik i zalecenie rotacji.
