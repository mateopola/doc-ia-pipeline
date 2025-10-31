import os, glob, joblib
from pathlib import Path
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from src.pipeline.ocr import pdf_to_text
from src.utils.text import clean_text

DATA_DIR = Path("/app/data/train")
OUT_PATH = Path("/app/data/models/classifier.joblib")


def load_dataset():
    texts, labels = [], []
    for cls_dir in DATA_DIR.glob("*"):
        if cls_dir.is_dir():
            label = cls_dir.name.upper()
            for pdf in glob.glob(str(cls_dir / "*.pdf")):
                txt = pdf_to_text(pdf, use_ocr=True, lang="spa")
                if txt.strip():
                    texts.append(clean_text(txt))
                    labels.append(label)
    return texts, labels


def main():
    X, y = load_dataset()
    if not X:
        print("No training PDFs found. Place files under /app/data/train/{CERT_CAMARA,RUT_DIAN}")
        return
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=13)

    vec = HashingVectorizer(ngram_range=(1, 2), alternate_sign=False,
                             n_features=2**20, norm="l2", lowercase=True)
    base = SGDClassifier(loss="log_loss", max_iter=5000, class_weight="balanced", n_jobs=-1)
    clf = CalibratedClassifierCV(base, method="isotonic", cv=3)

    pipe = Pipeline([("vec", vec), ("clf", clf)])
    pipe.fit(Xtr, ytr)

    print(classification_report(yte, pipe.predict(Xte)))
    labels = sorted(set(y))
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump((pipe, labels), OUT_PATH)
    print(f"[OK] modelo guardado en {OUT_PATH}")


if __name__ == "__main__":
    main()
