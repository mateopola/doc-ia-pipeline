import fitz  # PyMuPDF
import pytesseract
import cv2
import numpy as np
import multiprocessing as mp
from pdfminer.high_level import extract_text
from src.utils.text import clean_text


def _ocr_ndarray(img, lang="spa"):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_OTSU | cv2.THRESH_BINARY)
    return pytesseract.image_to_string(bw, lang=lang, config="--oem 1 --psm 6")


def _page_to_img(page, dpi=180):
    pix = page.get_pixmap(dpi=dpi, alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, 3)


def _ocr_doc(doc, dpi=180, lang="spa", max_workers=4):
    imgs = [_page_to_img(p, dpi=dpi) for p in doc]
    with mp.Pool(processes=min(max_workers, mp.cpu_count())) as pool:
        chunks = pool.starmap(_ocr_ndarray, [(im, lang) for im in imgs])
    return "\n".join(chunks)


def pdf_to_text(pdf_path: str, use_ocr: bool = True, dpi: int = 180, lang: str = "spa",
                fast_first_n: int = 2) -> str:
    # 1) Texto embebido
    try:
        txt = extract_text(pdf_path) or ""
        if txt.strip():
            return clean_text(txt)
    except Exception:
        pass

    if not use_ocr:
        return ""

    # 2) OCR primeras N páginas (rápido)
    doc = fitz.open(pdf_path)
    n = min(fast_first_n, len(doc))
    if n > 0:
        sub = fitz.open()
        for i in range(n):
            sub.insert_pdf(doc, from_page=i, to_page=i)
        first_txt = _ocr_doc(sub, dpi=dpi, lang=lang)
        if first_txt.strip():
            return clean_text(first_txt)

    # 3) OCR completo
    full_txt = _ocr_doc(doc, dpi=dpi, lang=lang)
    return clean_text(full_txt)
