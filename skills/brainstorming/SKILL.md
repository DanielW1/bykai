---
name: brainstorming
description: Prowadzenie ustrukturyzowanej burzy mózgów nad pomysłem na produkt, funkcję lub rozwiązanie problemu — dywergencja (generowanie opcji), konwergencja (ocena, wybór), zapis decyzji w docs/brainstorm/. Używaj, gdy użytkownik chce przemyśleć pomysł, zebrać opcje, porównać kierunki lub zaczyna projekt od zera i nie ma jeszcze PRD.
---

# Burza mózgów

Cel: z mglistego pomysłu dojść do **jednego wybranego kierunku** z jasno zapisanymi założeniami, odrzuconymi opcjami i pytaniami — materiału wejściowego dla PRD.

## Zasady prowadzenia

- Jesteś facylitatorem, nie wyrocznią: zadajesz pytania, proponujesz opcje, nazywasz założenia. Decyzje podejmuje człowiek.
- **Pytaj partiami po 2–4 pytania**, nie zasypuj listą 20 pytań. Każde pytanie z krótkim uzasadnieniem, po co je zadajesz, i — gdzie się da — z propozycją odpowiedzi do wyboru.
- Oddzielaj fazę generowania (bez oceniania) od fazy oceny.
- Kwestionuj założenia z szacunkiem: „Co musiałoby być prawdą, żeby to zadziałało?”.

## Przebieg

1. **Rama problemu** — dla kogo, jaki problem, jak dziś go rozwiązują, dlaczego teraz, jak wygląda sukces. Techniki: 5×Dlaczego, Jobs-To-Be-Done („Kiedy ___, chcę ___, aby ___”).
2. **Dywergencja** — wygeneruj 6–12 zróżnicowanych opcji. Techniki: SCAMPER, odwrócenie problemu („jak to zepsuć?”), analogie z innych branż, wersja minimalna vs. „moonshot”, ograniczenie sztuczne („gdyby to musiało działać bez backendu?”).
3. **Konwergencja** — oceń opcje w tabeli: wartość dla użytkownika, wysiłek, ryzyko (1–5), uzasadnienie. Wybierz 2–3 do pogłębienia. Dla każdej: kluczowe założenia, najtańszy sposób weryfikacji (rozmowa, prototyp, dane).
4. **Decyzja** — człowiek wybiera kierunek. Zapisz decyzję, odrzucone opcje z powodem i otwarte pytania.
5. **Zapis** — dokument `docs/brainstorm/BRAIN-<RRRRMMDD>-<slug>.md` według schematu [brainstorm](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/brainstorm.md), walidacja skryptem z `delivery-process`.
6. **Następny krok** — zaproponuj `/bykai:prd` z tym dokumentem jako źródłem.

## Antywzorce

- Przeskakiwanie od razu do technologii („zróbmy to w Next.js”) — technologie to `/bykai:stack`.
- Jedna opcja przedstawiona jako jedyna słuszna.
- Wymyślanie danych rynkowych — jeśli brak danych, zapisz to jako założenie do weryfikacji.
