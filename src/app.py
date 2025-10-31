from fastapi import FastAPI, UploadFile, File, Form
import tempfile, shutil

from src.pipeline.ocr import pdf_to_text
from src.pipeline.classify import DocClassifier
from src.pipeline.extract import extract_metadata
from src.config import MODEL_PATH, OCR_LANG, ABSTAIN_THR

api = FastAPI(title="Doc IA Pipeline (CPU) - Camara & RUT", version="0.3.0")
clf = DocClassifier(MODEL_PATH)


@api.on_event("startup")
def _load():
    try:
        clf.load()
    except Exception:
        # Start without a model; endpoints will still run OCR and return an error if needed
        pass


@api.get("/health")
def health():
    return {"ok": True}


@api.get("/version")
def version():
    return {"version": "0.3.0", "abstain_thr": ABSTAIN_THR}


@api.post("/classify")
async def classify(file: UploadFile = File(...), abstain_thr: float = Form(ABSTAIN_THR)):
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp.flush()
        text = pdf_to_text(tmp.name, use_ocr=True, lang=OCR_LANG)
    pred = clf.predict(text, abstain_thr=abstain_thr)
    return {"prediction": pred, "chars": len(text)}


@api.post("/extract")
async def extract(file: UploadFile = File(...), doc_class: str = Form(...)):
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp.flush()
        text = pdf_to_text(tmp.name, use_ocr=True, lang=OCR_LANG)
    meta = extract_metadata(text, doc_class=doc_class)
    return {"doc_class": doc_class, "metadata": meta}


@api.post("/classify_extract")
async def classify_extract(file: UploadFile = File(...), abstain_thr: float = Form(ABSTAIN_THR)):
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp.flush()
        text = pdf_to_text(tmp.name, use_ocr=True, lang=OCR_LANG)

    pred = clf.predict(text, abstain_thr=abstain_thr)
    if pred["label"] == "REVISAR_MANUAL":
        return {"prediction": pred, "metadata": None, "chars": len(text)}

    meta = extract_metadata(text, doc_class=pred["label"])
    return {"prediction": pred, "metadata": meta, "chars": len(text)}
