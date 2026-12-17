# DOEMS 3.0 - opzet reproduceerbare Alpha84 versus Alpha7.8 vergelijking

Status: opzet gestart; geen productiewijzigingen en geen fysieke batterijaansturing.

## Vastgelegde bronnen
- Anker EMS: bliek79/dummy-os-anker-ems, commit 6ff976ab8e0b3a9641c32372dc8d2fdafc55db7d, tag 0.0.1-alpha.84.
- DOEMS: bliek79/doems, herstelbranch doems3-rebuild-from-alpha78, basis tag v0.3.0-alpha.7.8 / commit bc348852c8254eba51d159ca84f1a0d2fbecf736.
- Historische Sheet: https://docs.google.com/spreadsheets/d/1CPVnKlXvjwyX_DCcndCylbAGrD4FkN9lRFdj4jKyi1w/edit ; tab EMS Decision Comparison.
- DOEMS Sheet: https://docs.google.com/spreadsheets/d/1TRmBvjTc6zSaLqrd1qiaJO2BFwvs1YEBekHUHmELp4s/edit ; tabs DOEMS EMS Plan & Decision, DOEMS EMS Execution, DOEMS R7 R8 Validation.

## Uitgangspunten
1. Oorspronkelijke Anker-beslissingsregels zijn norm. Geen nieuw ontwerp.
2. Vergelijk eerst uurprijzen/gelijke prijswaarden en identieke horizon; toets kwartierprijsuitbreiding afzonderlijk.
3. Beoordeel alleen gelijkwaardigheid op grond van identieke invoer, niet op basis van toevallig gelijktijdige live-snapshots.
4. Houd planning, uitvoering, scheduler, handmatige overrides en observatiemodus uit elkaar.
5. Tests draaien offline; productie-HA en actieve Anker EMS blijven ongemoeid.
6. Leg voor elke run broncommit, scenario-id, invoerhash, tijdzone, duur, uitkomsten, afwijkingen en bewijs vast.

## Eerste implementatiefase
- Controleer de bestaande historische Sheets: kolommen, timestamps, ontbrekende bronnen en exporteerbare referentiegevallen.
- Inventariseer voor beide echte Energy Need-implementaties de invoer, outputs, defaults en unitconversies.
- Maak vastgepinde fixtures (JSON) en een offline harness dat beide echte implementaties laadt.
- Produceer machineleesbaar JSON/CSV met per veld expected, actual, delta, classificatie, en runtime.
- Leg vergelijking vast in een NIEUW tabblad of kopie, niet in de bestaande historische registraties.
- Maak GitHub Actions workflow die op verzoek tests draait; schrijf pas automatisch naar Sheets na verificatie van bestaande veilige authenticatie.

## Voorgestelde testmatrix
- Geen PV, lage SOC / veiligheidsladen.
- PV-overschot, verschillende SOC.
- Aaneengesloten goedkope uren.
- Sterk wisselende kwartierprijzen (aparte uitbreidingsvalidatie).
- Hoge exportprijzen / trading.
- Handmatige actie / slotvoorrang.
- Herstart, planpersistentie en scheduler-wake-up.
- Ontbrekende/stale brondata (moet afzonderlijk als bronstatus worden gerapporteerd).

## Status en acceptatie
- Opzet: vastgelegd.
- Historische Sheets: gevonden, structuur deels geinspecteerd.
- Fixtures: nog niet gemaakt.
- Offline uitvoerbare vergelijking: nog niet gebouwd.
- Sheet-koppeling: nog niet geconfigureerd.
- Functionele gelijkwaardigheid: niet aangetoond.

## Besluit dat van gebruiker nodig is
Voorkeur voor resultaten: nieuw tabblad in bestaande DOEMS Sheet of een afzonderlijke kopie; originele EMS Decision Comparison blijft ongewijzigd.
