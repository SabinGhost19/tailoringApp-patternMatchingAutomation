# Croitor — împachetare și rulare pe Windows

Acest folder este o copie completă a aplicației, pregatită pentru a produce un
**executabil Windows** (`.exe`) care se transferă într-un `.zip` și rulează fără
să fie nevoie de Python, Node sau internet pe calculatorul-țintă.

> Important: executabilul Windows trebuie **construit pe un calculator Windows**
> (PyInstaller nu poate compila pentru Windows de pe Linux/Mac). Pașii de mai jos
> se fac o singură dată, pe o mașină Windows.

## 1. Necesar pe calculatorul de build (Windows)

- Windows 10 sau 11.
- **Python 3.11+** — de la <https://www.python.org/downloads/>; la instalare bifați
  **„Add python.exe to PATH"**.
- Node.js este necesar **doar dacă** modificați interfața (frontend-ul este deja
  construit în `backend/static`).

## 2. Construire

Dublu-clic pe **`build_windows.bat`** (sau rulați-l într-un `cmd` deschis în acest
folder). Scriptul:

1. creează un mediu virtual de build (`.venv-build`);
2. instalează dependențele (`Flask`, `openpyxl`, `waitress`, `pyinstaller`);
3. rulează `pyinstaller Croitor.spec`.

Rezultatul apare în **`dist\Croitor\`**, iar executabilul este **`dist\Croitor\Croitor.exe`**.

## 3. Distribuire și rulare

1. Arhivați folderul `dist\Croitor` într-un `.zip`.
2. Transferați `.zip`-ul pe calculatorul croitorului și dezarhivați-l.
3. Rulați **`Croitor.exe`**.
   - Se deschide o fereastră de consolă cu adresa aplicației și se deschide
     automat browserul la <http://127.0.0.1:5000>.
   - **Lăsați fereastra de consolă deschisă** cât folosiți aplicația; închiderea ei
     oprește serverul.

## 4. Unde se păstrează datele

La prima rulare, lângă `Croitor.exe` se creează un folder **`date\`** care conține:

- `date\data\croitor.sqlite` — baza de date (persoane, măsurători);
- `date\arhiva_gemx\` — fișierele `.gemx` (copiate inițial din pachet; aici se
  salvează și fișierele încărcate ulterior din aplicație).

Astfel, datele și încărcările **persistă** între rulări și nu se pierd la
actualizarea executabilului. Pentru un backup, copiați folderul `date\`.

## 5. Reconstruirea interfeței (opțional)

Doar dacă schimbați frontend-ul (Vue). Necesită Node.js:

```bat
cd frontend
npm install
npm run build
cd ..
```

Apoi rulați din nou `build_windows.bat`.

## 6. Variante și observații

- **Un singur fișier `.exe`** (în loc de folder): vedeți comentariul din finalul
  `Croitor.spec` (pornește puțin mai lent, dar e un singur fișier).
- **Antivirus / SmartScreen**: executabilul nu este semnat digital, așa că Windows
  poate afișa un avertisment la prima rulare („Run anyway"). Pentru distribuție
  largă, se recomandă semnarea cu un certificat code-signing.
- **Port ocupat**: aplicația folosește portul `5000`. Dacă e ocupat, închideți
  cealaltă aplicație care îl folosește.
