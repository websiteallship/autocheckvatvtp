@echo off
echo === Building VATExtractor.exe ===
echo.

:: Clean previous build
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del /q VATExtractor.spec 2>nul

:: Build
pyinstaller --onefile ^
  --windowed ^
  --name VATExtractor ^
  --hidden-import charset_normalizer ^
  --hidden-import pdfminer ^
  --hidden-import pdfminer.high_level ^
  --hidden-import pdfminer.layout ^
  --collect-all pdfplumber ^
  --collect-all customtkinter ^
  app.py

echo.
if exist dist\VATExtractor.exe (
    echo === Build SUCCESS ===
    echo Output: dist\VATExtractor.exe
    for %%A in (dist\VATExtractor.exe) do echo Size: %%~zA bytes
) else (
    echo === Build FAILED ===
    echo Check errors above.
)
pause
