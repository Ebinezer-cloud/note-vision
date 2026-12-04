# NoteVision AI

A dark, futuristic handwriting digitization workspace built with Flask, Tesseract OCR and OpenCV. Upload handwritten images or PDFs, extract English/Tamil text, edit and save notes, generate study summaries and revision prompts, and export TXT/DOCX/PDF files.

## Features

- English, Tamil and combined English + Tamil OCR
- Image upload: PNG, JPG, BMP, TIFF and WEBP
- PDF page OCR
- OpenCV preprocessing (grayscale, denoising and adaptive thresholding)
- Editable extracted text and OCR confidence estimate
- Offline extractive summary and revision-question prompts
- SQLite note library with search, reopen and delete
- TXT, DOCX and PDF export
- Responsive dark purple/blue interface
- Local Flask server; uploaded source files are removed after OCR processing

## Requirements

- Windows 10/11
- Python 3.10+
- Tesseract OCR installed separately
- Tesseract language data for `eng` and `tam`

### Install Tesseract

Install Tesseract OCR for Windows. During installation, select **English** and **Tamil** language data. If the executable is not at the default path, set an environment variable:

```bat
set TESSERACT_CMD=C:\Path\To\tesseract.exe
```

Verify language data:

```bat
tesseract --list-langs
```

The list should include `eng` and `tam`.

## Run on Windows

1. Extract the project ZIP.
2. Install Python 3.10 or newer.
3. Install Tesseract OCR and its English/Tamil language packs.
4. Double-click `run.bat`.
5. Open `http://127.0.0.1:5000` if the browser does not open automatically.

The first launch installs Python dependencies. An internet connection is needed for this initial installation.

## Manual setup

```bat
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

## Important notes

- Tesseract is a separate system application; installing the Python package `pytesseract` alone is not enough.
- Handwriting OCR quality depends on image clarity, handwriting style and available language data. Tesseract is strongest on clean, well-formed text and may struggle with cursive handwriting.
- The built-in summary and question generation are lightweight offline text-analysis utilities, not a cloud LLM. Treat generated study prompts as drafts and verify them against your source notes.
- PDF export currently uses a standard Latin font. Tamil characters may not render correctly in exported PDFs; use DOCX or TXT for Tamil content.
- The app binds to `127.0.0.1` and is intended for local use. It is not configured for public internet deployment or multi-user authentication.

## Project structure

```text
NoteVision-AI/
├── app.py
├── requirements.txt
├── run.bat
├── notevision.db       # created automatically
├── uploads/            # temporary OCR uploads
├── exports/            # generated export files
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── app.js
```

## License

MIT
