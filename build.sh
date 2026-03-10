#!/bin/bash
echo "=== Building VATExtractor ==="
echo

# Clean previous build
rm -rf build dist VATExtractor.spec

# Build
pyinstaller --onefile \
  --windowed \
  --name VATExtractor \
  --hidden-import charset_normalizer \
  --hidden-import pdfminer \
  --hidden-import pdfminer.high_level \
  --hidden-import pdfminer.layout \
  --collect-all pdfplumber \
  --collect-all customtkinter \
  app.py

echo
if [ -f "dist/VATExtractor" ] || [ -d "dist/VATExtractor.app" ]; then
    echo "=== Build SUCCESS ==="
    ls -lh dist/VATExtractor*
else
    echo "=== Build FAILED ==="
    echo "Check errors above."
fi
