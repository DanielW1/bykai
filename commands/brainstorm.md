---
description: Ustrukturyzowana burza mózgów nad pomysłem — rama problemu, generowanie i ocena opcji, decyzja, zapis w docs/brainstorm/
argument-hint: "<temat lub pomysł>"
---

Przeprowadź burzę mózgów na temat: **$ARGUMENTS**

1. Wczytaj skill `bykai:brainstorming` i `bykai:delivery-process`. Przejrzyj `docs/` pod kątem istniejącego kontekstu (wcześniejsze BRAIN, PRD).
2. Jeśli temat jest pusty — zapytaj, o czym ma być sesja.
3. **Rama problemu** — zadaj człowiekowi 2–4 pytania (dla kogo, jaki problem, jak wygląda sukces, ograniczenia). Czekaj na odpowiedzi.
4. **Dywergencja** — przekaż zebrany kontekst agentowi `brainstorm-facilitator` (tryb `diverge`); przedstaw opcje człowiekowi zwięźle i zapytaj, które pogłębić (lub czy dodać własne).
5. **Konwergencja** — agent `brainstorm-facilitator` (tryb `converge`) dla wybranych opcji; przedstaw tabelę i rekomendację. Decyzję podejmuje człowiek.
6. **Zapis** — agent `brainstorm-facilitator` (tryb `write`) z pełnym przebiegiem sesji: decyzja, odrzucone opcje, pytania.
7. Podsumuj i zaproponuj następny krok: `/bykai:prd`.
