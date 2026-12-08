"""Train and run the student performance regression model."""
from pathlib import Path
import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "ML regression" / "Student_Performance.csv"
MODEL_PATH = ROOT / "artifacts" / "performance_model.joblib"
FEATURES = ["Hours Studied", "Previous Scores", "Sleep Hours"]
TARGET = "Performance Index"


def train_model():
    data = pd.read_csv(DATA_PATH)
    x_train, x_test, y_train, y_test = train_test_split(
        data[FEATURES], data[TARGET], test_size=0.2, random_state=42
    )
    model = LinearRegression().fit(x_train, y_train)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": FEATURES}, MODEL_PATH)
    pred = model.predict(x_test)
    return {"rows": len(data), "mae": round(mean_absolute_error(y_test, pred), 2),
            "r2": round(r2_score(y_test, pred), 3), "path": str(MODEL_PATH)}


def predict_performance(hours_studied: float, previous_scores: float, sleep_hours: float,
                        what_if_study_hours: float | None = None):
    if not MODEL_PATH.exists():
        raise RuntimeError("Model is not trained. Run: python train_model.py")
    bundle = joblib.load(MODEL_PATH)
    values = [hours_studied, previous_scores, sleep_hours]
    if any(v < 0 for v in values) or hours_studied > 24 or sleep_hours > 24 or previous_scores > 100:
        raise ValueError("Use study/sleep hours from 0 to 24 and previous score from 0 to 100.")
    score = float(bundle["model"].predict(pd.DataFrame([values], columns=bundle["features"]))[0])
    result = {"predicted_performance_index": round(max(0, min(100, score)), 1),
              "scale": "0-100", "inputs": dict(zip(bundle["features"], values))}
    if what_if_study_hours is not None:
        if not 0 <= what_if_study_hours <= 24:
            raise ValueError("what_if_study_hours must be between 0 and 24.")
        alt = [what_if_study_hours, previous_scores, sleep_hours]
        alt_score = float(bundle["model"].predict(pd.DataFrame([alt], columns=bundle["features"]))[0])
        result["what_if"] = {"study_hours": what_if_study_hours,
                              "predicted_performance_index": round(max(0, min(100, alt_score)), 1)}
    return result
