# Indretningstool

Et interaktivt værktøj til indretningsplaner for kontorer. Det hele ligger i én HTML-fil uden server, database eller eksterne afhængigheder.

Værktøjet viser en anonymiseret stueetage. Et ekstra eksempel med en fiktiv kontoretage ligger i `examples/`. Begge kan lægges på GitHub Pages.

## Funktioner

- Plantegning med vægge, døre, trapper og rum
- Træk og slip af borde, fri rotation, opdeling af klynger og samling i klynger
- Initialer pr. plads, medarbejderliste og teams med farver
- Farvede områder med tæller for besatte og samlede pladser, og frie tekster på tegningen
- Gem, Gem som… og Åbn… som `.json`-fil (Stifinder i Edge/Chrome), scenarier, fortryd og gentag
- Eksport til PDF med plantegning og placeringsoversigt, og til PNG
- Ny grundplan ud fra et billede via Microsoft Copilot (kopiér og indsæt) eller Claude
- Indbygget vejledning med søgning, illustrationer og "Vis"-knapper
- Virker på pc og iPad (touch, knib for at zoome)

## Struktur

| Sti | Indhold |
|---|---|
| `src/index.html` | Kildefilen. Etagen ligger i `/*<SITE>*/`-blokken |
| `examples/*.site.js` | Ekstra etager, fx den fiktive kontoretage |
| `docs/` | De byggede sider til GitHub Pages og pc: `docs/index.html` og `docs/<eksempel>/index.html` |
| `scripts/build.py` | Bygger `docs/` og eventuelle private etager i `dist/` |
| `tests/` | Automatiske tests med Playwright |

## Etager

Alt, der er særligt for en etage, ligger i én `/*<SITE>*/`-blok: navn, tegning, borde, områder og teams.

- **Offentlige etager** lægges i `examples/<navn>.site.js` og bygges til `docs/<navn>/index.html`.
- **Private etager** lægges i `site/<navn>.site.js` og bygges til `dist/Indretningsplan-<navn>.html`. Både `site/` og `dist/` ignoreres af git.
- **Forbudte ord:** findes `site/forbudte-ord.txt` (én linje pr. ord), stopper bygningen, hvis et af ordene står i en offentlig fil. Brug den til fx firma- og stednavne.

## Byg og test

```bash
pip install playwright && python3 -m playwright install chromium
python3 scripts/build.py                     # bygger docs/ og dist/
python3 tests/test_funktioner.py             # 145 kontroller: pc med/uden Stifinder, iPad vandret og lodret
python3 tests/test_funktioner.py dist/Indretningsplan-<navn>.html   # samme test på en privat etage
python3 tests/test_sikkerhed.py              # manipuleret plan-fil: ingen kode køres, ingen eksterne kald
python3 tests/test_demo.py                   # røgtest af eksempel-etagen
```

Ret altid i `src/index.html`, og kør derefter `build.py`.

## Brug

- **Pc:** dobbeltklik på den byggede HTML-fil. Den åbner i Edge eller Chrome og virker uden internet.
- **iPad:** filen skal åbnes fra en webadresse i Safari, fx GitHub Pages eller et intranet. Åbnes den fra Filer-appen, vises kun en forhåndsvisning uden JavaScript, og siden viser en besked om det.

## GitHub Pages

**Settings → Pages → Branch: `main`, mappe: `/docs`.**

## Sikkerhed

- Ingen netværkskald, ingen eksterne scripts, skrifttyper eller billeder, og ingen tredjepartskode.
- Siden har kun adgang til de filer, brugeren selv vælger.
- Alle data, der indlæses fra filer, kladder eller Copilot-svar, renses: tal skal være tal, farver `#hex`, og tekst vises kun som tekst.
- Alle byggede filer har en Content-Security-Policy, der blokerer al netværkstrafik.
- Medarbejdernavne er persondata. Gem planer på godkendte drev, og brug "Ryd data i denne browser" på delte computere. Plan-filer (`*.json`) holdes ude af repoet via `.gitignore`.
