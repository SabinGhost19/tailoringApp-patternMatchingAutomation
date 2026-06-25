@echo off
setlocal
echo ============================================================
echo   Croitor - build Windows (PyInstaller, one-folder)
echo ============================================================

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo EROARE: Python 3 nu este instalat sau nu este in PATH.
  echo Instalati de la https://www.python.org/downloads/
  echo  ^(bifati "Add python.exe to PATH" la instalare^).
  echo.
  pause
  exit /b 1
)

echo.
echo [1/3] Creez mediul virtual de build...
python -m venv .venv-build
call .venv-build\Scripts\activate.bat

echo.
echo [2/3] Instalez dependentele...
python -m pip install --upgrade pip
pip install -r backend\requirements.txt pyinstaller
if errorlevel 1 (
  echo EROARE la instalarea dependentelor.
  pause
  exit /b 1
)

echo.
echo [3/3] Construiesc executabilul...
pyinstaller --noconfirm Croitor.spec
if errorlevel 1 (
  echo EROARE la PyInstaller.
  pause
  exit /b 1
)

echo.
echo ============================================================
echo   GATA
echo   Aplicatia:  dist\Croitor\Croitor.exe
echo   Distribuie: arhiveaza folderul  dist\Croitor  intr-un .zip
echo               si transfera-l. Userul dezarhiveaza si ruleaza
echo               Croitor.exe (se deschide singur in browser).
echo ============================================================
pause
