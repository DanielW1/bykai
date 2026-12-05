---
description: Przygotowanie lub aktualizacja dokumentu wymagań produktowych docs/prd.md
argument-hint: "[ścieżki źródeł, np. docs/brainstorm/BRAIN-...md]"
---

Przygotuj PRD. Źródła wskazane przez użytkownika: $ARGUMENTS

1. Wczytaj skille `bykai:prd-authoring` i `bykai:delivery-process`.
2. Zbierz źródła: wskazane pliki, `docs/brainstorm/*`, istniejące `docs/prd.md` (aktualizacja).
3. Ustal, czego brakuje (bank pytań w skillu). Zadawaj człowiekowi pytania partiami po 2–4, z propozycjami odpowiedzi, aż informacji wystarczy do napisania PRD. Nie przekraczaj 3 rund — resztę zapisz jako założenia/otwarte pytania.
4. Przekaż agentowi `product-manager` źródła i wszystkie odpowiedzi. Jeśli agent zwróci pytania — zadaj je człowiekowi i powtórz.
5. Opcjonalnie (zalecane): agent `artifact-reviewer` recenzuje `docs/prd.md`; poprawki blocker/major wprowadź przez `product-manager`.
6. Przedstaw podsumowanie PRD, założenia i otwarte pytania. Poproś o akceptację — po zgodzie ustaw `status: approved`.
7. Następne kroki: `/bykai:stack`, `/bykai:docs-init`, `/bykai:db-plan`, `/bykai:spec`.
