# Week 2: AI Architecture + OCR

Goal: understand the full AI system before diving into document OCR details.

## Structure

- `diagrams/ai_system_architecture.mmd`: Mermaid SA diagram for the full AI pipeline
- `diagrams/ai_system_architecture.md`: Markdown version with full architecture and OCR activity diagrams
- `src/ocr_pipeline.py`: OCR pipeline for images and PDFs
- `requirements.txt`: Python packages for this week
- `output/`: generated OCR text, chunks, and metadata

## Day Plan

### Day 1: SA Session

Draw the AI system architecture:

1. Input channels: upload, API, batch folder
2. Document processing: validation, OCR, parsing
3. Knowledge processing: cleaning, chunking, embedding
4. Storage: object storage, metadata DB, vector DB
5. Retrieval: search, reranking, prompt assembly
6. Generation: LLM answer, citations, guardrails
7. Observability: logs, metrics, human review

Use `diagrams/ai_system_architecture.mmd` as the deliverable diagram.

### Day 2-3: Basic OCR

Practice OCR with:

- Tesseract via `pytesseract`
- EasyOCR
- Multi-language settings such as `eng`, `vie`, or `eng+vie`

### Day 4: Image Preprocessing

Improve OCR accuracy with:

- grayscale
- denoise
- threshold
- deskew

### Day 5-6: PDF Processing

Extract PDF content with:

- `pdfplumber` for embedded text and tables
- `PyMuPDF` for rendering PDF pages to images
- OCR fallback for scanned pages

### Day 7: Cloud OCR & Chunking

Compare local OCR with cloud OCR concepts:

- Google Vision API style response
- page blocks, paragraphs, words
- confidence scores
- cleaned text chunks for RAG

## Setup

```powershell
cd week2-ai-architecture-ocr
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

External OCR engines:

- Tesseract must be installed separately for `pytesseract`.
- EasyOCR downloads models on first use.

## Run

Process one image or PDF:

```powershell
python src/ocr_pipeline.py --input path\to\document.pdf --engine auto --langs eng+vie
```

Force EasyOCR:

```powershell
python src/ocr_pipeline.py --input path\to\scan.png --engine easyocr --langs en,vi
```

Force Tesseract:

```powershell
python src/ocr_pipeline.py --input path\to\scan.png --engine tesseract --langs eng+vie
```

Outputs are saved under `output/<document-name>/`:

- `clean_text.txt`
- `chunks.json`
- `metadata.json`

## Deliverable

Create:

1. Clear SA diagram: `diagrams/ai_system_architecture.mmd`
2. OCR pipeline output from one real document:
   - cleaned text
   - chunks
   - metadata with page count and engine
