---
name: spec-authoring
description: Przekuwanie dokumentów analizy wymagań biznesowych (notatki, BRD, e-maile, transkrypcje, PRD) na specyfikację funkcjonalną SPEC-NNN — ekstrakcja wymagań REQ, wymagania funkcjonalne FR z kryteriami akceptacji Given/When/Then, reguły biznesowe, NFR, przypadki brzegowe, scenariusze e2e i macierz śledzenia. Używaj przy tworzeniu lub aktualizacji specyfikacji w docs/specs/.
---

# Tworzenie specyfikacji funkcjonalnej

Specyfikacja opisuje **obserwowalne zachowanie systemu** — wystarczająco precyzyjnie, by na jej podstawie (bez znajomości kodu) napisać testy. Nie opisuje implementacji.

## Przebieg

1. **Wejście**: dokumenty z `docs/requirements/` lub wskazane przez użytkownika (PDF, DOCX, MD, notatki), `docs/prd.md`, słownik i istniejące SPEC (by nie dublować i zachować numerację), `docs/database/db-plan.md`.
2. **Ekstrakcja wymagań** — przejdź dokument po dokumencie i wypisz każde stwierdzenie wymagające (musi/powinien/może, reguły, liczby, wyjątki) jako `REQ-NNN` ze wskazaniem źródła (plik + sekcja/strona) i streszczeniem. Nic nie pomijaj; to, co poza zakresem, oznacz jako poza zakresem.
3. **Analiza jakości wymagań** — dla każdego REQ sprawdź: jednoznaczność, kompletność, spójność z innymi REQ i PRD, testowalność, wykonalność. Wykryte problemy → **Otwarte pytania** (z informacją, które FR blokują) albo **Założenia** (gdy rozsądne domniemanie, wyraźnie oznaczone). Sprzeczności między źródłami zawsze jako pytanie.
4. **Podział na specyfikacje** — jedna SPEC = jeden spójny obszar funkcjonalny (np. „Uwierzytelnianie”, „Koszyk”). Duży dokument → kilka SPEC. Obszar < 3 FR → dołącz do pokrewnej SPEC.
5. **Wymagania funkcjonalne** `FR-NNN` — każde opisuje **jedno zachowanie**, w formie „System MUSI/POWINIEN ...”, ze źródłem (REQ) i priorytetem MoSCoW.
6. **Kryteria akceptacji** `AC-NNN.k` (numer FR + kolejny) w formacie Given/When/Then:
   - co najmniej jedno AC dla ścieżki pozytywnej i jedno dla błędu/brzegu na każde FR typu Must,
   - konkretne dane w przykładach (wartości graniczne z reguł: „5 nieudanych prób”, „kwota 0,00”),
   - Then opisuje **obserwowalny** rezultat (odpowiedź, stan widoczny przez API/UI, zdarzenie), nie stan wewnętrzny.
7. **Reguły biznesowe** `BR-NNN` — formuły, limity, warunki; wskaż FR, których dotyczą.
8. **NFR** `NFR-NNN` — mierzalne, ze sposobem weryfikacji.
9. **Przypadki brzegowe i błędy** — tabela sytuacja → zachowanie → AC. Systematycznie: puste/maksymalne wartości, duplikaty, współbieżność, brak uprawnień, niedostępność zależności, strefy czasowe, idempotencja.
10. **Scenariusze e2e** `E2E-n` — kluczowe ścieżki przechodzące przez wiele FR; ustaw `e2e: required` we frontmatterze zgodnie z regułami z `testing-strategy` §4.
11. **Macierz śledzenia** REQ → FR → AC (kolumna TASK uzupełniana przy dekompozycji). Każdy REQ w zakresie musi mieć FR.
12. **Zapis i walidacja**: `docs/specs/SPEC-NNN-<slug>.md` według schematu [spec](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/spec.md); walidator musi przejść. Status `review`.
13. **Bramka**: przedstaw człowiekowi podsumowanie (liczba FR/AC, założenia, **otwarte pytania**) i poproś o odpowiedzi/akceptację. `approved` możliwe dopiero bez otwartych pytań `- [ ]` (walidator to sprawdza).

## Zasady pisania

- Język słownika — te same pojęcia zawsze tymi samymi słowami; nowe pojęcie → do słownika.
- Słowa zakazane bez kryterium: „szybko”, „łatwo”, „intuicyjnie”, „odpowiednio”, „itp.”, „wszystkie możliwe”.
- Nie opisuj UI piksel po pikselu ani technologii; opisz informację i zachowanie.
- Aktualizacja zatwierdzonej SPEC: nowa wersja, wpis w historii zmian, ID nie są używane ponownie, zmienione FR oznacz w historii.
