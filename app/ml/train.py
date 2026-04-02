"""
ML Training Pipeline — PropIntel
---------------------------------
Dataset : Bengaluru_House_Data.csv (Kaggle)
Model   : K-Means Clustering (k=3)
Goal    : Classify apartments into Budget / Mid-range / Luxury

Run this ONCE before starting the server:
    python -m app.ml.train
"""

import os
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "../../dataset/Bengaluru_House_Data.csv")
MODEL_DIR   = os.path.join(BASE_DIR, "models")
MODEL_PATH  = os.path.join(MODEL_DIR, "kmeans_model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
LABEL_PATH  = os.path.join(MODEL_DIR, "cluster_labels.pkl")

os.makedirs(MODEL_DIR, exist_ok=True)


# ── Bangalore location → score mapping ────────────────────────────────────
# Score 1-5 based on how premium the area is
LOCATION_SCORES = {
    "whitefield": 4, "koramangala": 5, "indiranagar": 5,
    "hsr layout": 4, "jp nagar": 3, "electronic city": 3,
    "hebbal": 4, "yelahanka": 3, "marathahalli": 3,
    "sarjapur": 3, "btm layout": 3, "rajajinagar": 4,
    "malleshwaram": 4, "jayanagar": 4, "banashankari": 3,
    "vijayanagar": 3, "kr puram": 2, "hennur": 2,
    "devanahalli": 2, "tumkur road": 2,
}


def get_location_score(location: str) -> int:
    """Map a location string to a 1-5 score. Default 2 if unknown."""
    if not isinstance(location, str):
        return 2
    loc = location.lower().strip()
    for key, score in LOCATION_SCORES.items():
        if key in loc:
            return score
    return 2


def parse_sqft(sqft_val) -> float:
    """
    total_sqft in the dataset can be:
    - "1200" → 1200.0
    - "1000-1200" → average 1100.0
    Returns NaN if it cannot be parsed.
    """
    try:
        return float(sqft_val)
    except (ValueError, TypeError):
        sqft_str = str(sqft_val)
        if "-" in sqft_str:
            parts = sqft_str.split("-")
            try:
                return (float(parts[0]) + float(parts[1])) / 2
            except ValueError:
                return np.nan
        return np.nan


def parse_bedrooms(size_val) -> int:
    """
    'size' column looks like '3 BHK' or '4 Bedroom'.
    Extract the integer bedroom count.
    """
    try:
        return int(str(size_val).split()[0])
    except (ValueError, IndexError, AttributeError):
        return np.nan


def load_and_preprocess(path: str) -> pd.DataFrame:
    """
    Load raw CSV, clean it, engineer features.
    Returns a clean DataFrame with columns:
    [price, area, bedrooms, location_score]
    """
    print(f"[1/5] Loading dataset from: {path}")
    df = pd.read_csv(path)
    print(f"      Raw shape: {df.shape}")

    # Keep only columns we need
    df = df[["price", "total_sqft", "size", "location"]].copy()

    # Parse area and bedrooms
    df["area"]     = df["total_sqft"].apply(parse_sqft)
    df["bedrooms"] = df["size"].apply(parse_bedrooms)
    df["location_score"] = df["location"].apply(get_location_score)

    # Drop rows with missing values
    df = df.dropna(subset=["price", "area", "bedrooms"])
    df = df[df["price"] > 0]
    df = df[df["area"] > 0]
    df = df[df["bedrooms"] > 0]

    # Remove outliers using IQR on price
    Q1 = df["price"].quantile(0.05)
    Q3 = df["price"].quantile(0.95)
    df = df[(df["price"] >= Q1) & (df["price"] <= Q3)]

    print(f"      Clean shape: {df.shape}")
    return df[["price", "area", "bedrooms", "location_score"]]


def elbow_method(X_scaled: np.ndarray, max_k: int = 10):
    """
    Plot WCSS (Within-Cluster Sum of Squares) for k=2..max_k.
    Helps visually pick the best k. Saves plot to models/elbow.png
    """
    print("[2/5] Running elbow method...")
    wcss = []
    for k in range(2, max_k + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X_scaled)
        wcss.append(km.inertia_)

    plt.figure(figsize=(8, 4))
    plt.plot(range(2, max_k + 1), wcss, marker="o")
    plt.title("Elbow Method — Optimal k")
    plt.xlabel("Number of clusters (k)")
    plt.ylabel("WCSS")
    plt.tight_layout()
    elbow_path = os.path.join(MODEL_DIR, "elbow.png")
    plt.savefig(elbow_path)
    plt.close()
    print(f"      Elbow plot saved → {elbow_path}")


def train_kmeans(X_scaled: np.ndarray, k: int = 3):
    """Train K-Means with chosen k. Returns fitted model."""
    print(f"[3/5] Training K-Means with k={k}...")
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    model.fit(X_scaled)

    score = silhouette_score(X_scaled, model.labels_)
    print(f"      Silhouette Score: {score:.4f}  (higher is better, max=1.0)")
    return model


def map_clusters_to_labels(model: KMeans, df: pd.DataFrame, labels: np.ndarray) -> dict:
    """
    Map cluster numbers (0, 1, 2) to human-readable names.
    Strategy: rank clusters by median price → Budget / Mid-range / Luxury
    """
    print("[4/5] Mapping clusters to Budget / Mid-range / Luxury...")
    df = df.copy()
    df["cluster"] = labels

    # Median price per cluster
    medians = df.groupby("cluster")["price"].median().sort_values()
    cluster_map = {}
    tier_names = ["Budget", "Mid-range", "Luxury"]
    for rank, cluster_id in enumerate(medians.index):
        cluster_map[int(cluster_id)] = tier_names[rank]
        print(f"      Cluster {cluster_id} → {tier_names[rank]}  (median price: {medians[cluster_id]:.1f} L)")

    return cluster_map


def save_artifacts(model, scaler, cluster_map):
    """Save trained model, scaler, and label map as .pkl files."""
    print("[5/5] Saving model artifacts...")
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    joblib.dump(cluster_map, LABEL_PATH)
    print(f"      kmeans_model.pkl  → {MODEL_PATH}")
    print(f"      scaler.pkl        → {SCALER_PATH}")
    print(f"      cluster_labels.pkl→ {LABEL_PATH}")


def train():
    """Full training pipeline. Run once before starting the server."""
    df = load_and_preprocess(DATASET_PATH)

    features = ["price", "area", "bedrooms", "location_score"]
    X = df[features].values

    # Scale features so price doesn't dominate
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Optional: inspect elbow to confirm k=3 is right
    elbow_method(X_scaled)

    # Train with k=3
    model = train_kmeans(X_scaled, k=3)

    # Map cluster IDs → Budget / Mid-range / Luxury
    cluster_map = map_clusters_to_labels(model, df, model.labels_)

    # Persist everything
    save_artifacts(model, scaler, cluster_map)

    print("\n✅ Training complete! You can now start the server.")
    return model, scaler, cluster_map


if __name__ == "__main__":
    train()