"""CNN-based expression classification wrapper."""
from utils.image_utils import preprocess_face
from utils.model_utils import ModelUtils


class ExpressionClassifier:
    def __init__(self, model_utils: ModelUtils):
        self.model_utils = model_utils

    def ensure_ready(self):
        if not self.model_utils.model_exists():
            raise FileNotFoundError(
                "Trained model not found. Run `python train_model.py` first."
            )
        self.model_utils.load()

    def classify_face(self, face_bgr):
        arr = preprocess_face(face_bgr)
        return self.model_utils.predict(arr)