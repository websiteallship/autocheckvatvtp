# Build & Packaging Rules

## Packaging Tool

Always use **PyInstaller** for portable builds.

## Build Commands

```bat
:: Windows (build.bat)
pyinstaller --onefile --windowed --name VATExtractor ^
  --hidden-import charset_normalizer ^
  --hidden-import pdfminer ^
  --collect-all pdfplumber ^
  app.py
```

```bash
# Mac (build.sh)
pyinstaller --onefile --windowed --name VATExtractor \
  --hidden-import charset_normalizer \
  --hidden-import pdfminer \
  --collect-all pdfplumber \
  app.py
```

## Required Hidden Imports

Always include these in the build command:
- `charset_normalizer` — prevents `ModuleNotFoundError` at runtime
- `pdfminer` — pdfplumber dependency
- `--collect-all pdfplumber` — ensures all pdfplumber data files are bundled

## Output

| Platform | Output | Location |
|----------|--------|----------|
| Windows | `VATExtractor.exe` | `dist/VATExtractor.exe` |
| Mac | `VATExtractor.app` | `dist/VATExtractor.app` |

## Build Verification Checklist

- [ ] Build completes without `WARNING: Hidden import not found`
- [ ] Executable runs on clean machine without Python installed
- [ ] Open a sample PDF folder → extraction completes
- [ ] Output Excel opens correctly in Excel/LibreOffice
- [ ] No console window appears (windowed mode)

## Requirements

`requirements.txt` must always contain:
```
customtkinter
pdfplumber
openpyxl
pyinstaller
```

## Do NOT

- Do NOT use `--debug` in production builds
- Do NOT leave `build/` and `dist/` folders in version control
- Do NOT bundle test PDFs into the executable
