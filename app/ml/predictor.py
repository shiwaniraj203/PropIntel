"""
ML Predictor — PropIntel
-------------------------
Loads the trained K-Means model, scaler, and cluster labels at startup.
Called by the apartment service every time an admin adds an apartment.
"""

import os
import joblib
import numpy as np

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH  = os.path.join(BASE_DIR, "models/kmeans_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "models/scaler.pkl")
LABEL_PATH  = os.path.join(BASE_DIR, "models/cluster_labels.pkl")

# Loaded once at startup — not on every request
_model        = None
_scaler       = None
_cluster_map  = None


def load_model():
    """
    Load model artifacts into memory.
    Called once in main.py on app startup.
    Raises FileNotFoundError if train.py hasn't been run yet.
    """
    global _model, _scaler, _cluster_map

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "ML model not found. Please run: python -m app.ml.train"
        )

    _model       = joblib.load(MODEL_PATH)
    _scaler      = joblib.load(SCALER_PATH)
    _cluster_map = joblib.load(LABEL_PATH)
    print("✅ ML model loaded successfully.")


def predict_apartment_type(
    price: float,
    area: float,
    bedrooms: int,
    location_score: int
) -> str:
    """
    Predict apartment type using the loaded K-Means model.

    Args:
        price          : price in lakhs
        area           : total sq ft
        bedrooms       : number of bedrooms
        location_score : 1-5 score for the Bangalore area

    Returns:
        str: 'Budget', 'Mid-range', or 'Luxury'
    """
    if _model is None:
        raise RuntimeError("ML model is not loaded. Call load_model() first.")

    # Build feature array — same order as training
    features = np.array([[price, area, bedrooms, location_score]])

    # Scale using the same scaler fitted during training
    features_scaled = _scaler.transform(features)

    # Predict cluster
    cluster_id = int(_model.predict(features_scaled)[0])

    # Map cluster number to human label
    return _cluster_map.get(cluster_id, "Budget")