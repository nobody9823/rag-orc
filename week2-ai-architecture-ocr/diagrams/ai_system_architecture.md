# Week 2 AI Architecture + OCR Diagrams

## Full AI System Architecture

```mermaid
flowchart TD
    %% 1. Ingestion
    subgraph A[1. Ingestion]
        user[User Upload]
        api[API or Batch Job]
        folder[Shared Folder]
        ingest[Document Ingestion]
        validate[Validate Type, Size, Security]
        storage[(Object Storage)]

        user --> ingest
        api --> ingest
        folder --> ingest
        ingest --> validate
        validate --> storage
    end

    %% 2. Document Processing
    subgraph B[2. Document Processing]
        route{Document Type}
        pdftext[Digital PDF: pdfplumber]
        render[Scanned PDF: PyMuPDF Render]
        image[Image File]
        preprocess[Preprocess: grayscale, threshold, deskew]
        ocr[OCR: Tesseract, EasyOCR, Cloud OCR]
        clean[Clean and Normalize Text]
        tables[Extract Tables]
        chunk[Chunk Text]

        route -->|Digital PDF| pdftext
        route -->|Scanned PDF| render
        route -->|Image| image
        render --> preprocess
        image --> preprocess
        preprocess --> ocr
        pdftext --> clean
        ocr --> clean
        clean --> tables
        tables --> chunk
        clean --> chunk
    end

    %% 3. Indexing
    subgraph C[3. Indexing and Storage]
        embed[Embedding Model]
        vectordb[(Vector Database)]
        metadb[(Metadata Database)]

        chunk --> embed
        embed --> vectordb
        chunk --> metadb
        storage --> metadb
    end

    %% 4. Retrieval and Answering
    subgraph D[4. Retrieval and Answering]
        question[User Question]
        retrieve[Retriever]
        rerank[Rerank and Filter]
        prompt[Prompt with Context and Citations]
        llm[LLM]
        guardrails[Safety and Format Checks]
        answer[Answer with Sources]

        question --> retrieve
        retrieve --> rerank
        rerank --> prompt
        prompt --> llm
        llm --> guardrails
        guardrails --> answer
    end

    %% 5. Monitoring
    subgraph E[5. Monitoring]
        logs[Logs, Metrics, Confidence Scores]
        review[Human Review Queue]
        logs --> review
    end

    validate --> route
    vectordb --> retrieve
    metadb --> retrieve
    ocr --> logs
    retrieve --> logs
    llm --> logs
```

## OCR Pipeline Activity

```mermaid
flowchart TD
    start([Start]) --> input[Receive input file path]
    input --> exists{File exists?}
    exists -->|No| error[Raise FileNotFoundError]
    exists -->|Yes| type{File type}

    type -->|Image| load_image[Load image with Pillow]
    load_image --> preprocess[Preprocess image]

    type -->|PDF| pdf_text[Try pdfplumber text extraction]
    pdf_text --> enough{Text length >= threshold?}
    enough -->|Yes| clean[Clean text]
    enough -->|No| render_pdf[Render PDF pages with PyMuPDF]
    render_pdf --> preprocess

    preprocess --> gray[Grayscale]
    gray --> denoise[Denoise]
    denoise --> threshold[Threshold]
    threshold --> deskew[Deskew]
    deskew --> engine{OCR engine}

    engine -->|Tesseract| tesseract[pytesseract OCR]
    engine -->|EasyOCR| easyocr[EasyOCR]
    tesseract --> clean
    easyocr --> clean

    clean --> chunks[Split text into chunks]
    chunks --> metadata[Build metadata]
    metadata --> save[Save clean_text.txt, chunks.json, metadata.json]
    save --> done([Done])
```

## Output Files

```text
output/<document-name>/
  clean_text.txt
  chunks.json
  metadata.json
```
