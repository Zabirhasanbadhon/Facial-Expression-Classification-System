"""
Train a CNN for FER-2013 facial expression classification.

Prerequisites:
    - Download FER-2013 dataset from:
      https://www.kaggle.com/datasets/msambare/fer2013
    - Extract so that you have:
        dataset/fer2013/train/<class>/image.jpg
        dataset/fer2013/test/<class>/image.jpg

Usage:
    python train_model.py
Outputs:
    models/facial_expression_model.keras
    models/model_labels.json
    models/confusion_matrix.png
    models/training_history.png
"""
import os
import json
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras import layers, models, callbacks, optimizers
from sklearn.metrics import (classification_report, confusion_matrix,
                             accuracy_score, precision_recall_fscore_support)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(APP_DIR, "dataset", "fer2013")
TRAIN_DIR = os.path.join(DATASET_DIR, "train")
TEST_DIR = os.path.join(DATASET_DIR, "test")
MODELS_DIR = os.path.join(APP_DIR, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

IMG_SIZE = 48
BATCH_SIZE = 64
EPOCHS = 40
NUM_CLASSES = 7


def check_dataset():
    if not os.path.isdir(TRAIN_DIR) or not os.path.isdir(TEST_DIR):
        raise SystemExit(
            f"\n[ERROR] FER-2013 dataset not found at:\n  {TRAIN_DIR}\n"
            "Download from https://www.kaggle.com/datasets/msambare/fer2013\n"
            "and extract so that dataset/fer2013/train/<class>/ and "
            "dataset/fer2013/test/<class>/ exist.\n"
        )


def build_model():
    model = models.Sequential([
        layers.Input(shape=(IMG_SIZE, IMG_SIZE, 1)),

        layers.Conv2D(64, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.Conv2D(64, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        layers.Conv2D(128, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.Conv2D(128, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        layers.Conv2D(256, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.Conv2D(256, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.3),

        layers.Flatten(),
        layers.Dense(512, activation="relu"),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(NUM_CLASSES, activation="softmax"),
    ])
    return model


def main():
    check_dataset()

    # --- Generators ---
    train_gen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=12,
        zoom_range=0.12,
        width_shift_range=0.1,
        height_shift_range=0.1,
        horizontal_flip=True,
        fill_mode="nearest",
    )
    val_gen = ImageDataGenerator(rescale=1.0 / 255)

    train_data = train_gen.flow_from_directory(
        TRAIN_DIR, target_size=(IMG_SIZE, IMG_SIZE),
        color_mode="grayscale", batch_size=BATCH_SIZE,
        class_mode="categorical", shuffle=True, seed=42
    )
    val_data = val_gen.flow_from_directory(
        TEST_DIR, target_size=(IMG_SIZE, IMG_SIZE),
        color_mode="grayscale", batch_size=BATCH_SIZE,
        class_mode="categorical", shuffle=False
    )

    class_indices = train_data.class_indices
    labels = {v: k for k, v in class_indices.items()}
    with open(os.path.join(MODELS_DIR, "model_labels.json"), "w") as f:
        json.dump(labels, f, indent=2)
    print(f"\n[INFO] Class labels: {labels}")

    # --- Model ---
    model = build_model()
    model.compile(
        optimizer=optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary()

    model_path = os.path.join(MODELS_DIR, "facial_expression_model.keras")
    cb = [
        callbacks.ModelCheckpoint(model_path, monitor="val_accuracy",
                                  save_best_only=True, verbose=1),
        callbacks.EarlyStopping(monitor="val_accuracy", patience=8,
                                restore_best_weights=True),
        callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5,
                                    patience=3, min_lr=1e-6, verbose=1),
    ]

    history = model.fit(train_data, validation_data=val_data,
                        epochs=EPOCHS, callbacks=cb, verbose=1)

    # --- Evaluate ---
    val_data.reset()
    y_pred = model.predict(val_data, verbose=1)
    y_pred_labels = np.argmax(y_pred, axis=1)
    y_true = val_data.classes

    acc = accuracy_score(y_true, y_pred_labels)
    prec, rec, f1, _ = precision_recall_fscore_support(
        y_true, y_pred_labels, average="weighted", zero_division=0)

    print(f"\n=== Evaluation ===")
    print(f"Accuracy : {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall   : {rec:.4f}")
    print(f"F1-score : {f1:.4f}")
    print(classification_report(y_true, y_pred_labels,
                                target_names=[labels[i] for i in range(len(labels))]))

    # --- Confusion matrix ---
    cm = confusion_matrix(y_true, y_pred_labels)
    plt.figure(figsize=(8, 6))
    plt.imshow(cm, cmap="Blues")
    plt.title("Confusion Matrix")
    plt.colorbar()
    ticks = np.arange(len(labels))
    plt.xticks(ticks, [labels[i] for i in ticks], rotation=45)
    plt.yticks(ticks, [labels[i] for i in ticks])
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            plt.text(j, i, cm[i, j], ha="center", va="center",
                     color="white" if cm[i, j] > cm.max() / 2 else "black")
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS_DIR, "confusion_matrix.png"))
    plt.close()

    # --- Training history ---
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.plot(history.history["accuracy"], label="train")
    plt.plot(history.history["val_accuracy"], label="val")
    plt.title("Accuracy"); plt.legend()
    plt.subplot(1, 2, 2)
    plt.plot(history.history["loss"], label="train")
    plt.plot(history.history["val_loss"], label="val")
    plt.title("Loss"); plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS_DIR, "training_history.png"))
    plt.close()

    # Save best model (already saved via checkpoint)
    if not os.path.exists(model_path):
        model.save(model_path)

    # Save metrics
    with open(os.path.join(MODELS_DIR, "metrics.json"), "w") as f:
        json.dump({"accuracy": float(acc), "precision": float(prec),
                   "recall": float(rec), "f1": float(f1)}, f, indent=2)

    print(f"\n[DONE] Model saved to {model_path}")
    print(f"[DONE] Labels saved to {os.path.join(MODELS_DIR, 'model_labels.json')}")


if __name__ == "__main__":
    main()