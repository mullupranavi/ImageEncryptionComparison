
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import os
import uuid
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    roc_curve
)

from crypto_service import aes_encrypt_decrypt, chacha_encrypt_decrypt

from analysis import (
    calculate_entropy,
    calculate_encrypted_correlation,
    create_encrypted_visualization
)

from recommendation import recommend_algorithm


app = FastAPI(
    title="Image Encryption Comparison API",
    description="AES-GCM vs ChaCha20-Poly1305 with ML evaluation",
    version="2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://cipher-vision-frontend.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("visualizations", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

app.mount(
    "/visualizations",
    StaticFiles(directory="visualizations"),
    name="visualizations"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://imageencryptioncomparison.onrender.com",
        "https://YOUR-FRONTEND-NAME.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Image Encryption Comparison API is running!"
    }


# -----------------------------------
# ML FEATURE EXTRACTION
# -----------------------------------

def extract_features(encrypted_file, window_size=256):

    with open(encrypted_file, "rb") as f:
        data = f.read()

    features = []

    for start in range(0, len(data) - window_size + 1, window_size):

        chunk = np.frombuffer(
            data[start:start + window_size],
            dtype=np.uint8
        )

        histogram = np.bincount(chunk, minlength=256)
        probabilities = histogram / len(chunk)

        entropy = -np.sum(
            probabilities[probabilities > 0] *
            np.log2(probabilities[probabilities > 0])
        )

        std = np.std(chunk)

        correlation = 0

        if std > 0:
            correlation = np.corrcoef(
                chunk[:-1],
                chunk[1:]
            )[0, 1]

            if not np.isfinite(correlation):
                correlation = 0

        features.append([
            np.mean(chunk) / 255,
            std / 128,
            entropy / 8,
            np.mean(chunk == 0),
            len(np.unique(chunk)) / 256,
            correlation,
            np.mean(np.abs(np.diff(chunk))) / 255
        ])

    return features


# -----------------------------------
# ML EVALUATION
# -----------------------------------

def evaluate_ml_model(aes_file, chacha_file):

    aes_features = extract_features(aes_file)
    chacha_features = extract_features(chacha_file)

    # At least 8 samples from each algorithm
    if len(aes_features) < 8 or len(chacha_features) < 8:

        return {
            "status": "insufficient_data",
            "message": (
                "Upload a larger image to generate sufficient "
                "ciphertext samples for ML evaluation."
            ),
            "samples": {
                "aes": len(aes_features),
                "chacha": len(chacha_features)
            }
        }

    X = np.array(aes_features + chacha_features)

    # 0 = AES, 1 = ChaCha
    y = np.array(
        [0] * len(aes_features) +
        [1] * len(chacha_features)
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    auc = roc_auc_score(y_test, probabilities)

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    fpr, tpr, thresholds = roc_curve(
        y_test,
        probabilities
    )

    return {
        "status": "success",
        "task": "AES vs ChaCha ciphertext classification",
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "roc_auc": float(auc),
        "confusion_matrix": matrix.tolist(),
        "roc_curve": {
            "fpr": fpr.tolist(),
            "tpr": tpr.tolist()
        },
        "samples": {
            "aes": len(aes_features),
            "chacha": len(chacha_features),
            "training": len(X_train),
            "testing": len(X_test)
        },
        "note": (
            "Exploratory ciphertext classification. "
            "These metrics measure algorithm identification, "
            "not encryption security."
        )
    }


# -----------------------------------
# MAIN COMPARISON API
# -----------------------------------

@app.post("/compare")
async def compare_image(file: UploadFile = File(...)):

    filename = os.path.basename(file.filename or "image.png")

    unique_name = str(uuid.uuid4()) + "_" + filename

    file_path = os.path.join("uploads", unique_name)

    contents = await file.read()

    with open(file_path, "wb") as buffer:
        buffer.write(contents)

    # AES-GCM
    aes_result = aes_encrypt_decrypt(file_path)

    # ChaCha20-Poly1305
    chacha_result = chacha_encrypt_decrypt(file_path)

    # Entropy
    aes_entropy = calculate_entropy(
        aes_result["encrypted_file"]
    )

    chacha_entropy = calculate_entropy(
        chacha_result["encrypted_file"]
    )

    # Visualizations
    aes_visualization = create_encrypted_visualization(
        aes_result["encrypted_file"],
        "visualizations/aes_encrypted.png"
    )

    chacha_visualization = create_encrypted_visualization(
        chacha_result["encrypted_file"],
        "visualizations/chacha_encrypted.png"
    )

    # Correlation
    aes_h, aes_v, aes_d = calculate_encrypted_correlation(
        aes_result["encrypted_file"]
    )

    chacha_h, chacha_v, chacha_d = calculate_encrypted_correlation(
        chacha_result["encrypted_file"]
    )

    # Recommendation
    aes_score, chacha_score, recommendation = recommend_algorithm(
        aes_result["encryption_time"],
        aes_result["decryption_time"],
        chacha_result["encryption_time"],
        chacha_result["decryption_time"],
        aes_entropy,
        chacha_entropy
    )

    # ML evaluation
    ml_result = evaluate_ml_model(
        aes_result["encrypted_file"],
        chacha_result["encrypted_file"]
    )

    return {
        "filename": filename,

        "message": "Encryption comparison completed!",

        "aes_gcm": {
            **aes_result,
            "entropy": float(aes_entropy),
            "visualization": "/visualizations/aes_encrypted.png",
            "correlation": {
                "horizontal": float(aes_h),
                "vertical": float(aes_v),
                "diagonal": float(aes_d)
            }
        },

        "chacha20_poly1305": {
            **chacha_result,
            "entropy": float(chacha_entropy),
            "visualization": "/visualizations/chacha_encrypted.png",
            "correlation": {
                "horizontal": float(chacha_h),
                "vertical": float(chacha_v),
                "diagonal": float(chacha_d)
            }
        },

        "recommendation": {
            "aes_score": float(aes_score),
            "chacha_score": float(chacha_score),
            "recommended_algorithm": recommendation
        },

        "ml_evaluation": ml_result
    }
