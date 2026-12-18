<div align="center">

# 😊 Facial Expression Classification System


  <strong>Facial Expression Analysis Using Deep Learning</strong>
  <br>
  Video Processing · CNN Classification · Face Detection · Data Analytics
  <br><br>
  <img src="https://img.shields.io/badge/Python-3.10%20--%203.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/GUI-CustomTkinter-2C2C2C?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Computer%20Vision-OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/Deep%20Learning-TensorFlow-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white" />
  <img src="https://img.shields.io/badge/Dataset-FER--2013-009688?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=for-the-badge&logo=windows&logoColor=white" />


A premium, dark-themed Windows desktop application that analyzes facial expressions in video files using Haar Cascade face detection and a genuinely trained Convolutional Neural Network (CNN) on the FER-2013 dataset.

</div>

---

## 📌 Overview

The **Facial Expression Classification System** is a Python-based desktop application designed to detect faces in uploaded videos and classify their visible facial expressions using deep learning.

The system combines OpenCV-based face detection with a CNN trained on the FER-2013 facial expression dataset.

It analyzes video frames, detects multiple faces, assigns stable tracking IDs, and predicts one of seven expression categories for each detected face.

The application also provides an interactive dashboard, searchable analysis results, historical records, visual analytics, and CSV/PDF report generation.

**Everything runs locally.** Video files, face processing, predictions, and analysis records are handled on the user's machine. No data is uploaded to an external server.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10–3.12 | Core application development |
| CustomTkinter | Modern desktop GUI |
| OpenCV | Video processing and Haar Cascade face detection |
| Pillow | Image processing and display |
| TensorFlow / Keras | CNN training and inference |
| NumPy | Numerical computations |
| pandas | Data handling and CSV export |
| Matplotlib | Charts and visual analytics |
| SQLite3 | Analysis history and database management |
| ReportLab | PDF report generation |

---

## 🧠 CNN Model Architecture

The system uses a Convolutional Neural Network trained on FER-2013 facial images.

### Training Pipeline

```text
        ┌────────────────────────┐
        │ Download FER-2013       │
        │ Dataset from Kaggle     │
        └───────────┬────────────┘
                    │
                    ▼
        ┌────────────────────────┐
        │ Dataset Preparation     │
        │ Train / Test Splits     │
        └───────────┬────────────┘
                    │
                    ▼
        ┌────────────────────────┐
        │ Image Preprocessing     │
        │ Normalization           │
        └───────────┬────────────┘
                    │
                    ▼
        ┌────────────────────────┐
        │ CNN Model Training      │
        └───────────┬────────────┘
                    │
                    ▼
        ┌────────────────────────┐
        │ Model Evaluation        │
        │ Precision / Recall / F1 │
        └───────────┬────────────┘
                    │
                    ▼
        ┌────────────────────────┐
        │ Save Trained Model      │
        │ .keras                  │
        └───────────┬────────────┘
                    │
                    ▼
        ┌────────────────────────┐
        │ Load Model in Desktop   │
        │ Application             │
        └────────────────────────┘
```

### Model Evaluation

The training process generates:

- Classification metrics.
- Precision.
- Recall.
- F1-score.
- Confusion matrix.
- Training history plots.

```

**Expected training time:** Approximately 10–40 minutes on a mid-range CPU, with potentially shorter training time on supported GPU hardware. Actual time depends on hardware, dataset, and training configuration.

**Expected accuracy:** Approximately 63–68% is a reference range for this project on FER-2013, not a guaranteed result. Actual performance depends on training settings, preprocessing, and hardware-independent model configuration.

---

## 🔄 Application Workflow

| Step | Module | Description |
|---:|---|---|
| 1 | Dashboard | View overview and historical analysis statistics |
| 2 | Video Upload | Select a video and preview its first frame and metadata |
| 3 | Video Analysis | Configure frame interval and start processing |
| 4 | Results | Review searchable frame-by-frame predictions |
| 5 | Analytics | Explore expression distribution, timeline, and confidence charts |
| 6 | History | Browse, open, and delete previous analyses |
| 7 | Reports | Export analysis results as CSV or PDF |
| 8 | Settings | Configure preferences and inspect model/database paths |

### Video Analysis Process

1. Open the Video Upload page.
2. Browse and select an MP4, AVI, MOV, or MKV file.
3. Review the video preview and metadata.
4. Navigate to Video Analysis.
5. Choose the frame sampling interval.
6. Click **Start Analysis**.
7. Monitor the processing results.
8. Pause or cancel when necessary.
9. Open Results to inspect predictions.
10. Export a report or save the analysis history.

---

## 📁 Project Structure

```text
Facial_Expression_Classification System/
│
├── main.py
├── train_model.py
├── requirements.txt
├── README.md
│
├── modules/
│   └── Application modules
│
├── database/
│   └── SQLite database files
│
├── utils/
│   └── Helper functions and configurations
│
├── models/
│   ├── facial_expression_model.keras
│   ├── model_labels.json
│   ├── metrics.json
│   ├── confusion_matrix.png
│   └── training_history.png
│
├── dataset/
│   └── fer2013/
│       ├── train/
│       └── test/
│
└── exports/
    ├── csv/
    └── pdf/
```

*Generated models, databases, and exported reports are created as the application runs.*

---

## 🔧 Troubleshooting

| Problem | Solution |
|---|---|
| Model missing | Run `python train_model.py` and verify the model files exist inside `models/`. |
| Cannot open video | Check whether OpenCV can decode the video. Some HEVC/H.265 files may require additional system codecs. |
| TensorFlow installation fails | Use 64-bit Python 3.10–3.12 and try `pip install tensorflow==2.16.1` in a fresh virtual environment. |
| CustomTkinter window looks too small | Resize the window. The configured minimum size is 1200 × 750. |
| Model accuracy is low | Review training results, consider longer training, improve data augmentation, or adjust the learning rate. |
| Analysis freezes or stops | Check application error messages and verify that the video can be decoded by OpenCV. |
| Reports cannot be exported | Verify that the export directory is accessible and the required dependencies are installed. |

---

## 🔒 Privacy & Local Processing

**Your data stays on your computer.**

The application is designed for local processing:

- Video files are processed locally.
- Face detection runs through OpenCV.
- CNN predictions run using the locally saved model.
- Analysis history is stored in SQLite.
- CSV and PDF reports are generated locally.
- No video or prediction data is uploaded to an external server.

---

## ⚠️ Important Notes on Expression Analysis

The model classifies visible facial expressions. These predictions are estimates based on visual patterns learned from the FER-2013 dataset.

**A predicted facial expression is not definitive evidence of a person's internal emotional state, feelings, personality, or intentions.**

Additional limitations:

- Accuracy depends on face visibility, lighting, camera quality, and image resolution.
- Occlusion, extreme angles, blur, and multiple overlapping faces can reduce detection quality.
- Haar Cascade detection may miss faces in challenging conditions.
- IoU-based tracking is a simple tracking method and may not maintain identities perfectly in crowded scenes.
- FER-2013 is a limited dataset, so performance may vary across people and real-world environments.
- The expected accuracy range is not a guarantee of real-world performance.

---

## 👨‍💻 Developer

<p align="center">
  <b>Zabir Hasan</b>
  <br />
  Python Developer | Machine Learning Enthusiast
  <br />
  🌐 <a href="https://www.zabirhasan.com">www.zabirhasan.com</a>
</p>

---
