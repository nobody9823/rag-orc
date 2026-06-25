import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image

try:
    import cv2
except ModuleNotFoundError:
    cv2 = None

try:
    import fitz
except ModuleNotFoundError:
    fitz = None

try:
    import pdfplumber
except ModuleNotFoundError:
    pdfplumber = None

try:
    import pytesseract
except ModuleNotFoundError:
    pytesseract = None

try:
    import easyocr
except ModuleNotFoundError:
    easyocr = None


BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "output"
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}
PDF_EXTENSION = ".pdf"


@dataclass
class PageResult:
    page_number: int
    source: str
    engine: str
    text: str
    confidence: float | None = None


def load_image(path: Path) -> Image.Image:
    return Image.open(path).convert("RGB")


def preprocess_image(image: Image.Image, deskew: bool = True) -> Image.Image:
    if cv2 is None:
        return image

    array = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(array, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=30)
    threshold = cv2.threshold(
        denoised,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )[1]

    if deskew:
        threshold = deskew_image(threshold)

    return Image.fromarray(threshold)


def deskew_image(image_array: np.ndarray) -> np.ndarray:
    if cv2 is None:
        return image_array

    coords = np.column_stack(np.where(image_array < 255))
    if len(coords) == 0:
        return image_array

    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    height, width = image_array.shape[:2]
    center = (width // 2, height // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(
        image_array,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )


def tesseract_ocr(image: Image.Image, langs: str) -> tuple[str, float | None]:
    if pytesseract is None:
        raise RuntimeError("pytesseract is not installed.")

    data = pytesseract.image_to_data(
        image,
        lang=langs,
        output_type=pytesseract.Output.DICT,
        config="--psm 6",
    )
    words = []
    confidences = []

    for word, confidence in zip(data["text"], data["conf"]):
        word = word.strip()
        if not word:
            continue
        words.append(word)
        try:
            score = float(confidence)
        except ValueError:
            continue
        if score >= 0:
            confidences.append(score)

    text = " ".join(words)
    average_confidence = sum(confidences) / len(confidences) if confidences else None
    return text, average_confidence


def easyocr_ocr(image: Image.Image, langs: str) -> tuple[str, float | None]:
    if easyocr is None:
        raise RuntimeError("easyocr is not installed.")

    lang_list = [lang.strip() for lang in langs.split(",") if lang.strip()]
    if not lang_list:
        lang_list = ["en"]

    reader = easyocr.Reader(lang_list, gpu=False)
    results = reader.readtext(np.array(image), detail=1, paragraph=True)
    texts = []
    confidences = []

    for result in results:
        if len(result) == 3:
            _, text, confidence = result
            texts.append(text)
            confidences.append(float(confidence))
        elif len(result) == 2:
            _, text = result
            texts.append(text)

    average_confidence = sum(confidences) / len(confidences) if confidences else None
    return "\n".join(texts), average_confidence


def choose_engine(engine: str) -> str:
    if engine != "auto":
        return engine
    if pytesseract is not None:
        return "tesseract"
    if easyocr is not None:
        return "easyocr"
    raise RuntimeError("No OCR engine installed. Install pytesseract or easyocr.")


def extract_pdf_text(path: Path) -> list[PageResult]:
    if pdfplumber is None:
        return []

    results = []
    with pdfplumber.open(path) as pdf:
        for index, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            tables = page.extract_tables() or []
            table_text = tables_to_text(tables)
            combined = "\n".join(part for part in [text, table_text] if part.strip())
            if combined.strip():
                results.append(
                    PageResult(
                        page_number=index,
                        source="pdf_text",
                        engine="pdfplumber",
                        text=combined,
                    )
                )
    return results


def tables_to_text(tables: list[list[list[str | None]]]) -> str:
    lines = []
    for table_number, table in enumerate(tables, start=1):
        lines.append(f"TABLE {table_number}")
        for row in table:
            clean_row = [(cell or "").strip() for cell in row]
            lines.append(" | ".join(clean_row))
    return "\n".join(lines)


def render_pdf_pages(path: Path, dpi: int = 200) -> list[Image.Image]:
    if fitz is None:
        raise RuntimeError("PyMuPDF is not installed.")

    images = []
    scale = dpi / 72
    matrix = fitz.Matrix(scale, scale)

    with fitz.open(path) as document:
        for page in document:
            pixmap = page.get_pixmap(matrix=matrix, alpha=False)
            image = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)
            images.append(image)
    return images


def ocr_image_page(
    image: Image.Image,
    page_number: int,
    engine: str,
    langs: str,
    source: str,
) -> PageResult:
    processed = preprocess_image(image)

    if engine == "tesseract":
        text, confidence = tesseract_ocr(processed, langs)
    elif engine == "easyocr":
        text, confidence = easyocr_ocr(processed, langs)
    else:
        raise ValueError(f"Unsupported engine: {engine}")

    return PageResult(
        page_number=page_number,
        source=source,
        engine=engine,
        text=text,
        confidence=confidence,
    )


def process_document(path: Path, engine: str, langs: str, min_pdf_text_chars: int) -> list[PageResult]:
    if not path.exists():
        raise FileNotFoundError(path)

    engine = choose_engine(engine)
    suffix = path.suffix.lower()

    if suffix in IMAGE_EXTENSIONS:
        image = load_image(path)
        return [ocr_image_page(image, 1, engine, langs, "image")]

    if suffix == PDF_EXTENSION:
        text_results = extract_pdf_text(path)
        text_length = sum(len(result.text.strip()) for result in text_results)
        if text_length >= min_pdf_text_chars:
            return text_results

        images = render_pdf_pages(path)
        return [
            ocr_image_page(image, index, engine, langs, "pdf_ocr")
            for index, image in enumerate(images, start=1)
        ]

    raise ValueError(f"Unsupported file type: {suffix}")


def clean_text(text: str) -> str:
    text = text.replace("\x0c", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[dict]:
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    chunk_id = 1

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk_words = words[start:end]
        chunks.append(
            {
                "chunk_id": chunk_id,
                "start_word": start,
                "end_word": end,
                "text": " ".join(chunk_words),
            }
        )
        if end == len(words):
            break
        start = max(end - overlap, 0)
        chunk_id += 1

    return chunks


def save_outputs(input_path: Path, results: list[PageResult], chunk_size: int, overlap: int) -> Path:
    document_output_dir = OUTPUT_DIR / input_path.stem
    document_output_dir.mkdir(parents=True, exist_ok=True)

    combined_text = clean_text("\n\n".join(result.text for result in results))
    chunks = chunk_text(combined_text, chunk_size, overlap)

    metadata = {
        "input_file": str(input_path),
        "page_count": len(results),
        "engines": sorted({result.engine for result in results}),
        "sources": sorted({result.source for result in results}),
        "pages": [asdict(result) for result in results],
        "chunk_count": len(chunks),
    }

    (document_output_dir / "clean_text.txt").write_text(combined_text, encoding="utf-8")
    (document_output_dir / "chunks.json").write_text(
        json.dumps(chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (document_output_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return document_output_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="OCR pipeline for Week 2 AI Architecture training.")
    parser.add_argument("--input", required=True, help="Path to image or PDF document.")
    parser.add_argument(
        "--engine",
        choices=["auto", "tesseract", "easyocr"],
        default="auto",
        help="OCR engine. auto prefers pytesseract, then easyocr.",
    )
    parser.add_argument(
        "--langs",
        default="eng",
        help="Tesseract uses eng+vie format. EasyOCR uses en,vi format.",
    )
    parser.add_argument("--chunk-size", type=int, default=900)
    parser.add_argument("--overlap", type=int, default=120)
    parser.add_argument(
        "--min-pdf-text-chars",
        type=int,
        default=100,
        help="Use embedded PDF text if extracted text is at least this long.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    results = process_document(input_path, args.engine, args.langs, args.min_pdf_text_chars)
    output_dir = save_outputs(input_path, results, args.chunk_size, args.overlap)

    total_chars = sum(len(result.text) for result in results)
    print(f"Processed: {input_path}")
    print(f"Pages: {len(results)}")
    print(f"Characters: {total_chars}")
    print(f"Output: {output_dir}")


if __name__ == "__main__":
    main()

