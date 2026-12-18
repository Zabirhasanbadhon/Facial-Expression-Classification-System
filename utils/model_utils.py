"""Model loading and prediction wrapper."""
import os
import json
import threading
import numpy as np


class ModelUtils:
    def __init__(self, models_dir: str):
        self.models_dir = models_dir
        self.model_path = os.path.join(models_dir, "facial_expression_model.keras")
        self.labels_path = os.path.join(models_dir, "model_labels.json")
        self._model = None
        self._labels = None
        self._lock = threading.Lock()

    def model_exists(self) -> bool:
        return os.path.isfile(self.model_path) and os.path.isfile(self.labels_path)

    def load(self):
        if not self.model_exists():
            raise FileNotFoundError(
                "Trained model not found. Please run `python train_model.py` first."
            )
        with self._lock:
            if self._model is None:
                import tensorflow as tf
                self._model = tf.keras.models.load_model(self.model_path)
                with open(self.labels_path) as f:
                    self._labels = json.load(f)
        return self._model, self._labels

    def predict(self, preprocessed_face: np.ndarray):
        """preprocessed_face: shape (1, 48, 48, 1) already normalized."""
        model, labels = self.load()
        probs = model.predict(preprocessed_face, verbose=0)[0]
        idx = int(np.argmax(probs))
        expr = labels.get(str(idx), labels.get(idx, f"class_{idx}"))
        return expr, float(probs[idx]), probs