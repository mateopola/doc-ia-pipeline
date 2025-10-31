import joblib
import numpy as np


class DocClassifier:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.pipeline = None
        self.labels_ = None

    def load(self):
        self.pipeline, self.labels_ = joblib.load(self.model_path)

    def predict(self, text: str, abstain_thr: float = 0.85):
        proba = self.pipeline.predict_proba([text])[0]
        idx = int(np.argmax(proba))
        label = self.labels_[idx]
        conf = float(proba[idx])
        if conf < abstain_thr:
            return {"label": "REVISAR_MANUAL", "confidence": conf}
        return {"label": label, "confidence": conf}
