from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
from pathlib import Path
import sqlite3, uuid, os, re, io, shutil
from datetime import datetime
from PIL import Image
import cv2
import numpy as np
import pytesseract
from pytesseract import Output
import fitz
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
UPLOAD_DIR = ROOT / "uploads"
EXPORT_DIR = ROOT / "exports"
DB_PATH = ROOT / "notevision.db"
for folder in (UPLOAD_DIR, EXPORT_DIR):
    folder.mkdir(exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
ALLOWED = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp", ".pdf"}
TESSERACT_CMD = os.environ.get("TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if Path(TESSERACT_CMD).exists():
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS notes (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, content TEXT NOT NULL,
            filename TEXT, language TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        )""")
init_db()

def preprocess_image(image):
    """Improve contrast and reduce noise while preserving handwriting."""
    rgb = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, None, 12, 7, 21)
    # Adaptive threshold is useful for uneven paper lighting.
    processed = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, 11
    )
    return Image.fromarray(processed)

def ocr_image(image, language="eng+tam", preprocess=True):
    if preprocess:
        image = preprocess_image(image)
    config = "--oem 3 --psm 6"
    try:
        text = pytesseract.image_to_string(image, lang=language, config=config)
        data = pytesseract.image_to_data(image, lang=language, config=config, output_type=Output.DICT)
        scores = [float(x) for x in data.get("conf", []) if str(x).strip() not in ("-1", "") and float(x) >= 0]
        confidence = round(sum(scores) / len(scores), 1) if scores else 0
        return text.strip(), confidence
    except pytesseract.TesseractNotFoundError:
        raise RuntimeError("Tesseract OCR is not installed or was not found. Install Tesseract and set TESSERACT_CMD if needed.")
    except pytesseract.TesseractError as exc:
        raise RuntimeError(f"OCR language data is missing. Install the requested language packs (eng and tam). Details: {exc}")

def extract_pdf(path, language):
    document = fitz.open(path)
    chunks, confidences = [], []
    for page in document:
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        image = Image.open(io.BytesIO(pix.tobytes("png")))
        text, confidence = ocr_image(image, language)
        chunks.append(text)
        confidences.append(confidence)
    return "\n\n".join(f"--- Page {i+1} ---\n{t}" for i, t in enumerate(chunks)), round(sum(confidences)/len(confidences), 1) if confidences else 0

def clean_text(text):
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def summarize(text, max_sentences=4):
    """Lightweight offline extractive summary; no external AI service required."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?。])\s+|\n+", text) if len(s.strip()) > 25]
    if len(sentences) <= max_sentences:
        return " ".join(sentences) if sentences else text[:700]
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    stop = set("the and that this with from have were your their about into also then than when where which what while will would could should there these those been being".split())
    freq = {}
    for word in words:
        if word not in stop:
            freq[word] = freq.get(word, 0) + 1
    scored = []
    for i, sentence in enumerate(sentences):
        tokens = re.findall(r"\b[a-zA-Z]{3,}\b", sentence.lower())
        score = sum(freq.get(w, 0) for w in tokens) / max(len(tokens), 1)
        scored.append((score, i, sentence))
    chosen = sorted(sorted(scored, reverse=True)[:max_sentences], key=lambda x: x[1])
    return " ".join(item[2] for item in chosen)

def generate_questions(text, count=5):
    """Create revision prompts from sentences and headings, not factual guarantees."""
    lines = [re.sub(r"^[#\-\d.\s]+", "", x).strip() for x in text.splitlines()]
    candidates = [x for x in lines if 25 <= len(x) <= 180]
    if not candidates:
        candidates = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 25]
    questions = []
    starters = ["Explain", "What is meant by", "Describe", "Why is", "Write a short note on"]
    for i, item in enumerate(candidates):
        item = item.rstrip(".")
        if item.endswith("?"):
            continue
        if len(questions) >= count:
            break
        questions.append(f"{starters[i % len(starters)]}: {item}?")
    return questions or ["Review the main ideas in these notes and write three questions in your own words."]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/health")
def health():
    tess = shutil.which("tesseract") or (TESSERACT_CMD if Path(TESSERACT_CMD).exists() else None)
    languages = []
    if tess:
        try:
            languages = pytesseract.get_languages(config="")
        except Exception:
            pass
    return jsonify({"ok": True, "tesseract_found": bool(tess), "tesseract_path": tess,
                    "languages": languages, "required_languages_ready": "eng" in languages and "tam" in languages})

@app.route("/api/ocr", methods=["POST"])
def run_ocr():
    upload = request.files.get("file")
    language = request.form.get("language", "eng+tam")
    if not upload or not upload.filename:
        return jsonify(error="Choose an image or PDF first."), 400
    suffix = Path(secure_filename(upload.filename)).suffix.lower()
    if suffix not in ALLOWED:
        return jsonify(error="Unsupported file type. Use PNG, JPG, TIFF, WEBP or PDF."), 400
    if language not in ("eng", "tam", "eng+tam"):
        return jsonify(error="Unsupported language selection."), 400
    saved = UPLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"
    upload.save(saved)
    try:
        if suffix == ".pdf":
            text, confidence = extract_pdf(saved, language)
        else:
            with Image.open(saved) as im:
                text, confidence = ocr_image(im, language)
        text = clean_text(text)
        return jsonify(text=text, confidence=confidence, filename=secure_filename(upload.filename),
                       chars=len(text), words=len(text.split()))
    except Exception as exc:
        return jsonify(error=str(exc)), 500
    finally:
        try: saved.unlink(missing_ok=True)
        except Exception: pass

@app.route("/api/notes", methods=["GET", "POST"])
def notes():
    if request.method == "GET":
        q = request.args.get("q", "").strip()
        with db() as con:
            if q:
                rows = con.execute("SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY updated_at DESC",
                                   (f"%{q}%", f"%{q}%")).fetchall()
            else:
                rows = con.execute("SELECT * FROM notes ORDER BY updated_at DESC").fetchall()
        return jsonify([dict(r) for r in rows])
    data = request.get_json(force=True)
    title = (data.get("title") or "Untitled note").strip()[:120]
    content = clean_text(data.get("content") or "")
    if not content:
        return jsonify(error="Add some text before saving."), 400
    note_id = data.get("id") or uuid.uuid4().hex
    now = datetime.now().isoformat(timespec="seconds")
    with db() as con:
        con.execute("""INSERT INTO notes(id,title,content,filename,language,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET title=excluded.title,
        content=excluded.content, filename=excluded.filename, language=excluded.language,
        updated_at=excluded.updated_at""",
        (note_id, title, content, data.get("filename"), data.get("language"), now, now))
    return jsonify(id=note_id, title=title, content=content, updated_at=now)

@app.route("/api/notes/<note_id>", methods=["DELETE"])
def delete_note(note_id):
    with db() as con:
        con.execute("DELETE FROM notes WHERE id=?", (note_id,))
    return jsonify(ok=True)

@app.route("/api/ai", methods=["POST"])
def ai_tools():
    data = request.get_json(force=True)
    content = clean_text(data.get("content") or "")
    if not content:
        return jsonify(error="Extract or enter some text first."), 400
    return jsonify(summary=summarize(content), questions=generate_questions(content))

@app.route("/api/export/<kind>", methods=["POST"])
def export(kind):
    data = request.get_json(force=True)
    title = (data.get("title") or "NoteVision Notes").strip()[:100]
    content = clean_text(data.get("content") or "")
    if not content:
        return jsonify(error="There is no text to export."), 400
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", title).strip("_") or "notes"
    path = EXPORT_DIR / f"{safe}_{uuid.uuid4().hex[:6]}.{kind}"
    if kind == "txt":
        path.write_text(content, encoding="utf-8")
        mime = "text/plain"
    elif kind == "docx":
        doc = Document()
        doc.add_heading(title, 0)
        for paragraph in content.split("\n"):
            doc.add_paragraph(paragraph)
        doc.save(path)
        mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    elif kind == "pdf":
        c = canvas.Canvas(str(path), pagesize=A4)
        width, height = A4
        y = height - 55
        c.setFont("Helvetica-Bold", 16); c.drawString(48, y, title[:70]); y -= 30
        c.setFont("Helvetica", 10)
        for line in content.splitlines():
            # Basic Latin PDF font; Unicode/Tamil PDF export needs an embedded Tamil font.
            for wrapped in [line[i:i+105] for i in range(0, max(len(line),1), 105)]:
                if y < 50:
                    c.showPage(); c.setFont("Helvetica", 10); y = height - 50
                c.drawString(48, y, wrapped.encode("latin-1", "replace").decode("latin-1"))
                y -= 15
        c.save()
        mime = "application/pdf"
    else:
        return jsonify(error="Unsupported export format."), 400
    return send_file(path, as_attachment=True, download_name=path.name, mimetype=mime)

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="File is too large. Maximum upload size is 20 MB."), 413

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
