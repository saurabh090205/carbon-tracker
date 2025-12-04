# Tesseract OCR Installation Guide

The EcoTrack application now uses Tesseract OCR for bill extraction. You need to install Tesseract on your system.

## Windows Installation

1. **Download Tesseract**:
   - Visit: https://github.com/UB-Mannheim/tesseract/wiki
   - Download the latest installer (e.g., `tesseract-ocr-w64-setup-5.3.3.exe`)

2. **Install Tesseract**:
   - Run the installer
   - **Important**: During installation, note the installation path (usually `C:\Program Files\Tesseract-OCR`)
   - Make sure to install the English language data

3. **Add to PATH** (if not done automatically):
   - Open System Properties → Environment Variables
   - Add `C:\Program Files\Tesseract-OCR` to your PATH variable
   - Or set `TESSDATA_PREFIX` environment variable to point to the tessdata folder

4. **Verify Installation**:
   ```powershell
   tesseract --version
   ```
   You should see version information.

## Linux Installation

```bash
sudo apt update
sudo apt install tesseract-ocr
tesseract --version
```

## macOS Installation

```bash
brew install tesseract
tesseract --version
```

## Testing

After installation, restart your terminal and verify:
```bash
tesseract --version
```

Then restart your backend server:
```bash
cd backend
uvicorn main:app --reload
```

## Troubleshooting

If you get "Tesseract not found" error:
1. Verify Tesseract is in PATH
2. Restart your terminal/IDE
3. On Windows, you may need to set the path in Python:
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```
