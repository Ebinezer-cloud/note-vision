# ✨ NoteVision AI – Smart Document Intelligence & Notes Studio

**Turn handwritten notes into digital knowledge.**

NoteVision AI is a smart document digitization and study assistant designed to convert handwritten notes, scanned documents, and PDF pages into editable digital text.

Built with Python, Flask, Tesseract OCR, OpenCV, and JavaScript, NoteVision AI supports English and Tamil text recognition, intelligent note organization, automatic summaries, practice question generation, and document exports.

---

## 🚀 Features

### 📄 1. Intelligent OCR Recognition
- Extract text from handwritten notes and scanned documents.
- Supports English and Tamil OCR.
- Combined English + Tamil recognition.
- Supports PNG, JPG, JPEG, BMP, TIFF, WEBP, and PDF.
- Image preprocessing using OpenCV.
- Noise reduction and adaptive thresholding.
- Displays extracted text and OCR confidence estimates.
- Supports documents up to 20 MB.

### 🧠 2. AI Study Assistant
Transform your extracted notes into useful study material.

**Quick Summary**
- Extracts important sentences from your notes.
- Creates concise summaries using text analysis.
- Helps organize lengthy study material.

**Practice Question Generator**
- Generates revision questions from extracted content.
- Creates question prompts using available text.
- Helps prepare study material for revision.

*Note: The study assistant uses local text-analysis algorithms rather than an external generative AI model.*

### 📝 3. Smart Notes Editor
- Edit extracted text directly.
- Rename notes.
- View word and character counts.
- Copy extracted content.
- Save notes for future access.

### 📚 4. Personal Notes Library
- Store notes using SQLite.
- Search saved notes.
- Reopen previously saved notes.
- Delete unwanted notes.
- Maintain a local collection of study materials.

### 📤 5. Document Export
Export your notes into multiple formats:

- TXT – Plain text document.
- DOCX – Microsoft Word document.
- PDF – Portable Document Format.

### 🎨 6. Modern User Interface
- Futuristic dark interface.
- Purple and blue visual theme.
- Responsive dashboard.
- Drag-and-drop document upload.
- Interactive OCR workspace.
- Dedicated notes library.
- Clean document editor.

### 🔒 7. Local & Private Processing
- Runs on your local Windows computer.
- Uses a local Flask server.
- Stores notes in a local SQLite database.
- Removes uploaded source files after OCR processing.
- No cloud AI API key required.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Frontend | HTML5, CSS3, JavaScript |
| OCR Engine | Tesseract OCR |
| Image Processing | OpenCV, Pillow |
| Numerical Processing | NumPy |
| PDF Processing | PyMuPDF |
| Database | SQLite |
| Word Export | python-docx |
| PDF Export | ReportLab |
| OCR Integration | Pytesseract |

---

## 📂 Project Structure

```text
NoteVision-AI/
│
├── app.py
├── run.bat
├── requirements.txt
├── README.md
├── .gitignore
│
├── uploads/
│   └── .gitkeep
│
├── exports/
│   └── .gitkeep
│
├── templates/
│   └── index.html
│
└── static/
    ├── style.css
    └── app.js
```

---

## ⚙️ Installation & Setup

### 1. Prerequisites

Install the following software:

- Python 3.10 or newer
- Tesseract OCR
- English language data (`eng`)
- Tamil language data (`tam`)

### 2. Install Tesseract OCR

Download and install Tesseract OCR for Windows.

During installation, make sure to include English and Tamil language data.

Default installation path:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

If Tesseract is installed in another location, configure the `TESSERACT_CMD` environment variable.

### 3. Download the Project

```bash
git clone https://github.com/YOUR-USERNAME/NoteVision-AI.git
```

Navigate into the project directory:

```bash
cd NoteVision-AI
```

### 4. Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### 5. Launch the Application

Double-click:

```text
run.bat
```

The launcher installs the required Python dependencies and starts the Flask application.

### 6. Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

Your NoteVision AI workspace is ready!

---

## 🔍 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Open the main application |
| `/api/health` | GET | Check OCR installation and language availability |
| `/api/ocr` | POST | Extract text from uploaded documents |
| `/api/notes` | GET | Retrieve and search saved notes |
| `/api/notes` | POST | Save or update a note |
| `/api/notes/<id>` | DELETE | Delete a saved note |
| `/api/ai` | POST | Generate summaries and practice questions |
| `/api/export/<kind>` | POST | Export notes into TXT, DOCX, or PDF |

---

## ⚠️ Important Notes & Limitations

- OCR quality depends on image clarity, handwriting style, and installed language data.
- Tesseract works best with clear, well-formed text and may struggle with cursive handwriting.
- Tamil OCR requires the Tamil Tesseract language pack.
- Summary and question generation use lightweight offline text-analysis algorithms.
- Tamil characters may not render correctly in PDF exports because the current PDF implementation uses a standard Latin font. TXT and DOCX are preferable for Tamil content.
- The application is configured for local use and is not designed for public multi-user deployment.
- An internet connection is required during the initial Python dependency installation. The Google Fonts used by the interface may also require internet access.

---

## 🔮 Future Improvements

- Advanced handwriting recognition.
- More Indian language OCR support.
- AI-powered semantic summarization.
- Improved question generation.
- Tamil-compatible PDF export.
- Note categorization and tagging.
- Advanced document search.
- Cloud synchronization.
- AI-powered study recommendations.

---

## 🎯 Project Objective

The main objective of NoteVision AI is to simplify the process of digitizing handwritten study materials and make learning resources easier to organize, access, edit, and revise.

It combines OCR technology, local text analysis, and a modern workspace to create a convenient digital learning environment.

---

## 👨‍💻 Author

**Ebinezer Jeba Samuel**

- GitHub: https://github.com/Ebinezer-cloud
- LinkedIn: https://www.linkedin.com/in/ebinezer-n-ab8b61392/
- LeetCode: https://leetcode.com/u/6UPtksX3aM/

---

## 📜 License

This project is licensed under the MIT License.

---

<p align="center">
  **NoteVision AI – From Handwritten Notes to Digital Knowledge.** ✨
</p>
