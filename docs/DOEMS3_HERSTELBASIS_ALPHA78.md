# DOEMS 3.0 - herstelbasis Alpha 7.8 (stap 1)

Status: **VASTGEZET ALS ONTWIKKELBASIS** - 16 december 2026.

## Exacte bron
- Repository: `bliek79/doems`
- Oorspronkelijke release-tag: `v0.3.0-alpha.7.8`
- **Ongewijzigde basiscommit**: `bc348852c8254eba51d159ca84f1a0d2fbecf736`
- Permanente herstelbranch: `doems3-rebuild-from-alpha78`
- De herstelbranch is rechtstreeks vanaf deze exacte commit gemaakt. Dit document is de enige toevoeging in stap 1.
- De tag `v0.3.0-alpha.7.8` blijft onaangetast.

## Waarom dit de basis is
De originele 7.8 planner is op vijf synthetische 72-uurs/288-kwartier-scenario's getest:
3.526, 4.467, 6.628, 5.120 en 3.530 seconden. De latere 8.11 overschreed
in vier van die vijf gevallen 150 seconden. Dit toont een snelle basis,
maar **niet** dat 7.8 al dezelfde strategie of uitkomsten als Anker Alpha84 heeft.

## Autoritatieve functionele referentie
- `bliek79/dummy-os-anker-ems`
- tag `0.0.1-alpha.84`
- commit `6ff976ab8e0b3a9641c32372dc8d2fdafc55db7d`
- De Anker Alpha84 bron in `tests/fixtures/alpha84/planner_preview.py`
  is byte-identiek aan de originele `custom_components/anker_ems/planner_preview.py`.
- De bronvergelijking heeft aangetoond dat 7.8 nog geen volledige functionele
  kopie is: aparte Plan72-strategie, Action Bridge en Energy Need; Scheduler
  en fysieke uitvoering nog niet op Anker-niveau.

## Onveranderlijke projectafspraken
1. Geen eigen strategie, eigen prioriteiten of extra beperkingen.
2. Eerst exacte Anker Alpha84-functie en gedrag vaststellen, daarna alleen
   de noodzakelijke aanpassing voor native kwartierprijzen doorvoeren.
3. Behoud aaneengesloten uitvoerbare laadvensters, handmatige voorrang,
   drie persistente slots en de oorspronkelijke EMS-verantwoordelijkheden.
4. Elk hoofdstuk aantoonbaar vergelijken met Anker Alpha84 op dezelfde
   input en volledige output, inclusief SOC, energie, prijzen, planning
   en slotgedrag.
5. Geen wijzigingen aan de geïnstalleerde Alpha 8.11; geen fysieke
   batterijaansturing, merge, tag of release zonder bewezen keten.
6. Nieuwe ontwikkelstappen op deze herstelbranch; elke stap afzonderlijk
   met bronvergelijking, tests en expliciete acceptatie.

## Stap 1 acceptatie
- [x] Exacte 7.8-tag en commit in GitHub vastgesteld.
- [x] Afzonderlijke herstelbranch vanaf die commit gemaakt.
- [x] Oorspronkelijke tag en bestaande productiecode niet gewijzigd.
- [x] Baseline en projectafspraken vastgelegd.
- [ ] Stap 2 (Energy Need) nog niet gestart.

## Bronnen van eerdere audits
- 7.8 benchmark: https://github.com/bliek79/doems/actions/runs/49773570288
- 8.11 benchmark: https://github.com/bliek79/doems/actions/runs/49770725824
- Alpha 7.8 versus Anker Alpha84 audit:
  https://github.com/bliek79/doems/blob/doems3-alpha78-baseline-verification/docs/DOEMS3_ALPHA78_VS_ANKER_ALPHA84_SOURCE_AUDIT.md
