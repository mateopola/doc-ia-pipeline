import os

MODEL_PATH = os.getenv("MODEL_PATH", "/app/data/models/classifier.joblib")
OCR_LANG = os.getenv("OCR_LANG", "spa")
ABSTAIN_THR = float(os.getenv("ABSTAIN_THR", "0.85"))
