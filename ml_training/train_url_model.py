"""
ThreatScanAI: train the URL phishing model.

Data:     dataset/Real_URLs_Phishing_Dataset.csv (11,430 real URLs, half phishing), from Hugging Face
          'pirocheto/phishing-url'. Only the URL text and the label are used.
Features: backend/app/services/url_features.py, the same function the live app calls.
Run:      python ml_training/train_url_model.py   (no internet needed)
"""

import json
import os
import sys

import pandas as pd
import xgboost as xgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE_DIR)
sys.path.insert(0, os.path.join(ROOT, "backend"))
from app.services.url_features import FEATURE_DESCRIPTIONS, FEATURE_NAMES, extract_features, parse_url  # noqa: E402

DATASET = os.path.join(ROOT, "dataset", "Real_URLs_Phishing_Dataset.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")


def new_model() -> xgb.XGBClassifier:
    return xgb.XGBClassifier(n_estimators=400, max_depth=6, learning_rate=0.06, subsample=0.85, colsample_bytree=0.7,
                             min_child_weight=2, random_state=42, eval_metric="logloss")


def scores(y_true, y_pred) -> dict:
    return {"accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
            "precision": round(float(precision_score(y_true, y_pred)), 4),
            "recall": round(float(recall_score(y_true, y_pred)), 4),
            "f1_score": round(float(f1_score(y_true, y_pred)), 4)}


def main() -> None:
    df = pd.read_csv(DATASET, usecols=["url", "status", "Split_Allocation"])
    X = pd.DataFrame([extract_features(u) for u in df["url"]], columns=FEATURE_NAMES)
    y = (df["status"] == "phishing").astype(int)
    website = df["url"].map(lambda u: parse_url(u).registered_domain)
    train = df["Split_Allocation"].str.startswith("Training")
    print(f"{len(df):,} URLs: {train.sum():,} for training, {(~train).sum():,} for testing, {len(FEATURE_NAMES)} features")

    # 1. The dataset's own train/test split
    model = new_model().fit(X[train], y[train])
    predicted = model.predict(X[~train])
    held_out = scores(y[~train], predicted)
    matrix = confusion_matrix(y[~train], predicted).tolist()
    print(f"Test set:            {held_out}  confusion matrix {matrix}")

    # 2. Harder and more realistic: no website appears in both training and testing
    unseen = scores(y, cross_val_predict(new_model(), X, y, groups=website, cv=GroupKFold(5)))
    print(f"Websites never seen: {unseen}")

    # 3. A simple model on the same features, for comparison
    simple = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(X[train], y[train])
    baseline = scores(y[~train], simple.predict(X[~train]))
    print(f"Logistic Regression: {baseline}")

    os.makedirs(MODELS_DIR, exist_ok=True)
    model.save_model(os.path.join(MODELS_DIR, "url_risk_model.json"))
    schema = {
        "model_name": "ThreatScanAI URL Risk XGBoost Classifier",
        "dataset": "Hugging Face pirocheto/phishing-url (11,430 real website URLs)",
        "target_encoding": {"0": "Legitimate", "1": "Phishing"},
        "feature_count": len(FEATURE_NAMES),
        "feature_names": FEATURE_NAMES,
        "feature_descriptions": FEATURE_DESCRIPTIONS,
        "metrics": {**held_out, "test_samples": int((~train).sum()), "confusion_matrix": matrix,
                    "unseen_websites": {**unseen, "samples": len(df)}, "baseline_logistic_regression": baseline},
    }
    with open(os.path.join(MODELS_DIR, "feature_schema.json"), "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)
    print(f"Saved the model and its scores to {MODELS_DIR}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import shap
    except ImportError:
        print("SHAP chart skipped: run  pip install shap matplotlib  to draw it.")
        return
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    sample = X[~train].iloc[:500]
    shap.summary_plot(shap.TreeExplainer(model).shap_values(sample), sample, show=False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUTS_DIR, "shap_summary.png"), dpi=150)
    print(f"Saved the SHAP chart to {OUTPUTS_DIR}")


if __name__ == "__main__":
    main()
