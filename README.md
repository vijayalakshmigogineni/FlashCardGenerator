# AI PDF Flashcard Generator

Simple Streamlit app that extracts text from PDFs and generates rule-based flashcards.

Quick features:
- Upload a PDF and extract text (using `pdfplumber`, with `PyPDF2` fallback).
- Sentence segmentation using `spaCy` for better quality.
- Generates up to 20 flashcards using simple patterns ("is", "are", "used for").

Getting started

1. Create and activate a virtual environment (recommended):

```bash
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate  # macOS / Linux
```

2. Install requirements:

```bash
pip install -r requirements.txt
```

3. Download the spaCy English model:

```bash
python -m spacy download en_core_web_sm
```

4. Run the app:

```bash
streamlit run app.py
```

Run tests:

```bash
pytest -q
```

Notes
- If `pdfplumber` fails to extract text for a PDF, the app will attempt a `PyPDF2` fallback.
- The flashcard generation is intentionally simple; replace or extend `generate_flashcards()` to improve quality.