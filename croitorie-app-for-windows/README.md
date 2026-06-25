# Croitor — Potrivire tipare

Aplicație pentru croitor: introduci măsurătorile unui client nou, iar aplicația găsește în baza de
date cel mai apropiat tipar (cei mai apropiați vecini) — separat pentru **veston** și **pantaloni** —
și returnează numele fișierelor `.gemx` din Gemini CAD.

- **Backend:** Python + Flask + SQLite (un singur fișier pe disc), fără ORM.
- **Frontend:** Vue 3 + Vite. În producție, Flask servește și SPA-ul, și API-ul, pe același port.
- **Fără autentificare.** Interfață în limba română.

## Structură

```
backend/    app.py (factory + entrypoint), config.py, db.py, matching.py, parsing.py,
            validation.py, fields.py, seed.py, seed_data.py, schema.sql, routes/, tests/
frontend/   vite.config.js, src/{main.js, App.vue, router.js, api.js, fields.js, styles.css,
            views/, components/}
data/       croitor.sqlite  (generat de scriptul de seed)
```

## Instalare

```bash
make install        # creează venv, instalează dependențele Python și npm
```

Sau manual:

```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt pytest
cd frontend && npm install
```

## Inițializare bază de date (seed)

Importă cele 10 persoane din fișierul Excel sursă și atașează fișierele `.gemx`:

```bash
make seed           # idempotent (upsert după nume)
make reseed         # --reset: reconstruiește tabelul de la zero
```

Fișierul Excel și folderul cu `.gemx` sunt localizate automat prin căutare; se pot suprascrie cu
variabilele de mediu `CROITOR_XLSX` și `GEMX_ARCHIVE_DIR`.

## Rulare

### Producție (un singur server)

```bash
make build          # construiește SPA-ul în backend/static
make serve          # Flask servește SPA + API pe http://127.0.0.1:5000
```

La prima rulare, dacă baza de date este goală, `make serve` o populează automat din CSV-uri.

### Dezvoltare (două procese)

```bash
make dev-api        # Flask (API) pe :5000
make dev-ui         # Vite (UI) pe :5173, cu proxy /api -> :5000
```

Deschide `http://localhost:5173`. Proxy-ul Vite face cererile same-origin, deci nu e nevoie de CORS.

## Teste

```bash
make test           # pytest pentru parsing, matching și API
```

## Baza de date

Baza de referință este populată din tabelele de măsurători Gemini CAD per persoană
(`arhivă plotter/.../TABELE DIMENSIUNI/VESTON *.csv` și `PANT *.csv`). Pentru fiecare persoană se
extrag măsurătorile-țintă din CSV-ul de veston și din cel de pantaloni și se atașează cele două
fișiere `.gemx`. Valorile pentru talie, șold și bust sunt stocate ca **jumătăți (1/2)**, exact ca în
CSV-uri.

## Cum funcționează potrivirea

Două căutări independente, pe câte un set de măsurători, cu distanță euclidiană **ponderată** pe valori
standardizate (z-score). Măsurătorile prioritare au pondere mai mare (domină potrivirea) și sunt
afișate primele, marcate, în tabelul de diferențe.

- **Veston:** `1/2 Bust`, `Lățime spate`, `1/2 Talie`, `1/2 Șold`, `Lg. mijloc spate`, `Biceps`,
  `Lg. mânecă` → fișier `VUB-*.gemx`. Prioritar: **Bust**, apoi **Lățime spate**.
- **Pantaloni:** `Pulpă`, `1/2 Șold`, `1/2 Talie`, `Lg. pantalon` → fișier `PUB-*.gemx`.
  Prioritar: **Pulpă** și **Șold**.

Detalii:

- **Se folosesc doar câmpurile completate** de croitor; un câmp lăsat gol este exclus complet din
  calcul. O valoare lipsă pe partea de referință se imputează cu media coloanei.
- Talie, șold și bust se introduc ca valori **1/2** (câmpuri etichetate „1/2 …").
- Rezultatul afișează **procentul de potrivire** (100% = identic), o etichetă de apropiere, și
  **diferențele detaliate în cm** pentru fiecare măsurătoare (prioritarele primele).
- Se returnează cea mai bună potrivire plus următoarele 3 candidate (extensibile).

## Funcționalități interfață

- **Temă deschisă / închisă** (light/dark), cu reținerea preferinței și respectarea setării sistemului.
- **Iconuri Material Symbols** (Google Fonts), încărcate prin CDN. Pentru utilizare complet offline,
  fontul poate fi găzduit local în `frontend/public` și referit din `index.html`.
- În tabul **Bază de date**, tabelul afișează doar detaliile esențiale; un clic pe o linie deschide un
  panou lateral cu toate măsurătorile. Din editare se poate **încărca un fișier `.gemx`**: backendul îl
  mută în arhivă cu un nume generat automat (`VUB-…`/`PUB-…`, conform formatului existent), actualizează
  baza de date și **nu șterge** fișierul asociat anterior.

## API (rezumat)

| Metodă | Rută | Descriere |
|--------|------|-----------|
| GET | `/api/persons?q=` | Listă + căutare după nume |
| GET | `/api/persons/<id>` | O persoană |
| POST | `/api/persons` | Adaugă |
| PUT | `/api/persons/<id>` | Modifică |
| DELETE | `/api/persons/<id>` | Șterge |
| POST | `/api/persons/import` | Import CSV (multipart `file`; antet pe numele câmpurilor) |
| GET | `/api/persons/template` | Șablon CSV |
| POST | `/api/match` | Potrivire (măsurători → top 4 veston + top 4 pantaloni, cu procent și diferențe în cm) |
| GET | `/api/files/<veston\|pantaloni>/<id>` | Descarcă fișierul `.gemx` din arhivă |
| POST | `/api/files/upload/<veston\|pantaloni>/<id>` | Încarcă un `.gemx`; îl mută în arhivă cu nume autogenerat |
| GET | `/api/meta/fields` | Metadatele câmpurilor |
| GET | `/api/health` | Stare |

## Note

- Seed-ul citește CSV-urile Gemini (`TABELE DIMENSIUNI`) cu biblioteca standard (tolerant la
  encoding și la antetul `sep=;`). Numele măsurătorilor sunt mapate la câmpuri în `backend/seed_data.py`.
- Persoana este legată de CSV-uri și de fișierele `.gemx` după nume (`backend/seed_data.PERSON_FILE_MAP`).
