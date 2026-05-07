import streamlit as st
import streamlit.components.v1 as components
import pdfplumber
import re
import pandas as pd

# Optional: spaCy for sentence segmentation
try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        try:
            from spacy.cli import download
            download("en_core_web_sm")
            nlp = spacy.load("en_core_web_sm")
        except Exception:
            nlp = None
except Exception:
    nlp = None


# -----------------------------
# Extract text from uploaded PDF (pdfplumber with PyPDF2 fallback)
# -----------------------------
def extract_text_from_pdf(uploaded_file):
    text = ""
    try:
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
    except Exception:
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(uploaded_file)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
        except Exception:
            pass
    return text


# -----------------------------
# Generate flashcards (spaCy sentence segmentation)
# -----------------------------
def generate_flashcards(text, max_cards=20, use_is=True, use_are=True, use_used_for=True):
    flashcards = []
    if not text or text.strip() == "":
        return flashcards

    if nlp:
        doc = nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents]
    else:
        sentences = re.split(r'[.!?]\s+', text)

    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 20:
            continue

        if use_is and " is " in sentence:
            parts = sentence.split(" is ", 1)
            question = f"What is {parts[0].strip()}?"
            answer = parts[1].strip()
            flashcards.append((question, answer))
        elif use_are and " are " in sentence:
            parts = sentence.split(" are ", 1)
            question = f"What are {parts[0].strip()}?"
            answer = parts[1].strip()
            flashcards.append((question, answer))
        elif use_used_for and " used for " in sentence:
            parts = sentence.split(" used for ", 1)
            question = f"What is {parts[0].strip()} used for?"
            answer = parts[1].strip()
            flashcards.append((question, answer))

    return flashcards[:max_cards]


# -----------------------------
# Build flip-card HTML (rendered via components.html to avoid Streamlit stripping CSS)
# -----------------------------
def build_flashcard_html(flashcards):
    cards_inner = ""
    for i, (question, answer) in enumerate(flashcards):
        q = question.replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#39;")
        a = answer.replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#39;")
        cards_inner += f"""
        <div class="fc-scene" onclick="this.classList.toggle('flipped')" title="Click to flip">
          <div class="fc-card">
            <div class="fc-front">
              <div class="fc-q-badge">Question</div>
              <div class="fc-q-text">{q}</div>
              <div class="fc-hint">&#x21BA; tap to reveal</div>
            </div>
            <div class="fc-back">
              <div class="fc-a-badge">Answer</div>
              <div class="fc-a-text">{a}</div>
              <div class="fc-auto-note">Auto-generated — review for accuracy.</div>
            </div>
          </div>
        </div>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}

      body {{
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        background: transparent;
        padding: 4px 2px 12px;
      }}

      .fc-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
        gap: 16px;
      }}

      .fc-scene {{
        perspective: 900px;
        height: 175px;
        cursor: pointer;
      }}

      .fc-card {{
        width: 100%;
        height: 100%;
        position: relative;
        transform-style: preserve-3d;
        transition: transform 0.55s cubic-bezier(0.4, 0.2, 0.2, 1);
        border-radius: 14px;
      }}

      .fc-scene.flipped .fc-card {{
        transform: rotateY(180deg);
      }}

      .fc-front,
      .fc-back {{
        position: absolute;
        inset: 0;
        backface-visibility: hidden;
        -webkit-backface-visibility: hidden;
        border-radius: 14px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        padding: 16px 14px;
        text-align: center;
      }}

      .fc-front {{
        background: #ffffff;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.07);
        transition: border-color 0.2s, box-shadow 0.2s;
      }}

      .fc-scene:hover .fc-front {{
        border-color: #93c5fd;
        box-shadow: 0 4px 16px rgba(59, 130, 246, 0.15);
      }}

      .fc-back {{
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        box-shadow: 0 2px 10px rgba(59, 130, 246, 0.1);
        transform: rotateY(180deg);
      }}

      .fc-q-badge {{
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        background: #dbeafe;
        color: #1e40af;
        border-radius: 20px;
        padding: 3px 10px;
        margin-bottom: 10px;
      }}

      .fc-a-badge {{
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        background: #d1fae5;
        color: #065f46;
        border-radius: 20px;
        padding: 3px 10px;
        margin-bottom: 10px;
      }}

      .fc-q-text {{
        font-size: 13.5px;
        font-weight: 600;
        color: #0f172a;
        line-height: 1.45;
      }}

      .fc-a-text {{
        font-size: 13px;
        color: #1e3a5f;
        line-height: 1.5;
      }}

      .fc-hint {{
        font-size: 11px;
        color: #94a3b8;
        margin-top: 10px;
      }}

      .fc-auto-note {{
        font-size: 10px;
        color: #94a3b8;
        margin-top: 8px;
        font-style: italic;
      }}
    </style>
    </head>
    <body>
      <div class="fc-grid">
        {cards_inner}
      </div>
    </body>
    </html>
    """
    return html


# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="AI PDF Flashcard Generator", layout="wide")

st.markdown(
    """
    <style>
    .app-title {text-align: center; font-size: 2.2rem; margin-bottom: 0.1rem}
    .app-sub   {text-align: center; color: #6c6c6c; margin-top: 0; margin-bottom: 1.2rem}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div class='app-title'>AI PDF to Flashcards Generator</div>", unsafe_allow_html=True)
st.markdown("<div class='app-sub'>Upload a study PDF, preview extracted text, and generate quick flashcards.</div>", unsafe_allow_html=True)

# Sidebar
st.sidebar.header("Settings")
max_cards = st.sidebar.slider("Max flashcards", 1, 50, 20)
show_extracted = st.sidebar.checkbox("Show extracted text", False)
use_is = st.sidebar.checkbox("Use 'is' pattern", True)
use_are = st.sidebar.checkbox("Use 'are' pattern", True)
use_used_for = st.sidebar.checkbox("Use 'used for' pattern", True)

left_col, right_col = st.columns([1, 2])

with left_col:
    st.markdown("**Upload PDF**")
    uploaded_file = st.file_uploader("Choose a PDF file to analyze", type=["pdf"])
    if uploaded_file:
        st.success(f"Uploaded: {uploaded_file.name}")
        st.markdown("---")
        st.markdown("**Settings summary**")
        st.write(f"Max cards: {max_cards}")
        st.write(
            f"Patterns: {'is' if use_is else ''} {'are' if use_are else ''} {'used for' if use_used_for else ''}"
        )
        st.markdown("---")
        st.info("Tip: enable 'Show extracted text' in the sidebar to inspect parsing.")

with right_col:
    if uploaded_file is not None:
        with st.spinner("Extracting text..."):
            text = extract_text_from_pdf(uploaded_file)

        if not text or text.strip() == "":
            st.warning("No extractable text found in the PDF.")
        else:
            if show_extracted:
                st.subheader("Extracted Text Preview")
                st.text_area("Extracted text", value=text[:20000], height=300)

            flashcards = generate_flashcards(
                text, max_cards=max_cards, use_is=use_is, use_are=use_are, use_used_for=use_used_for
            )

            if flashcards:
                st.markdown(
                    f"**Generated Flashcards ({len(flashcards)})** "
                    f"<span style='font-size:12px; color:#94a3b8; font-weight:400;'>"
                    f"Click any card to flip &amp; reveal the answer</span>",
                    unsafe_allow_html=True,
                )

                # Calculate iframe height: ~195px per row, ~3 cards per row at default width
                cols_per_row = 3
                num_rows = max(1, -(-len(flashcards) // cols_per_row))  # ceiling division
                iframe_height = num_rows * 205 + 30

                html_content = build_flashcard_html(flashcards)
                components.html(html_content, height=iframe_height, scrolling=False)

                df = pd.DataFrame(flashcards, columns=["question", "answer"])
                csv = df.to_csv(index=False)
                st.download_button("Download CSV", csv, file_name="flashcards.csv", mime="text/csv")

            else:
                st.warning("Could not generate flashcards from this PDF with the selected settings.")
    else:
        st.info("Upload a PDF on the left to begin.")