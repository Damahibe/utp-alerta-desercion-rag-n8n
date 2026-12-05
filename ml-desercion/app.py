"""
Microservicio FastAPI de Predicción Temprana de Deserción Universitaria + SHAP (XAI).
Integrado en la red Docker `rag-network` para consumo directo desde n8n.
"""

import json
from pathlib import Path
from typing import Any, Optional

import joblib
import numpy as np
import pandas as pd
import shap
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import train_model

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"
ARTIFACT_PATH = ARTIFACTS_DIR / "model_artifact.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics_report.json"

app = FastAPI(
    title="UTP - API de Predicción de Deserción Universitaria (ML + SHAP)",
    description=(
        "Servicio de inferencia supervisada (Random Forest / XGBoost) con explicabilidad "
        "local SHAP entrenado sobre el dataset UCI (DOI 10.24432/C5MC89) para alertas tempranas en n8n."
    ),
    version="1.0.0",
)

STATE: dict[str, Any] = {}


def load_or_train():
    if not ARTIFACT_PATH.exists() or not METRICS_PATH.exists():
        train_model.main()

    artifact = joblib.load(ARTIFACT_PATH)
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    explainer = shap.TreeExplainer(artifact["model"])
    STATE["artifact"] = artifact
    STATE["metrics"] = metrics
    STATE["explainer"] = explainer


@app.on_event("startup")
def startup_event():
    load_or_train()


class PredictRequest(BaseModel):
    codigo_estudiantil: str = Field(default="UTP-2026-TEST", description="Código del estudiante")
    nombre_completo: str = Field(default="Estudiante de Prueba", description="Nombre completo")
    carrera: str = Field(default="Ingeniería de Sistemas y Computación", description="Programa académico")
    email: Optional[str] = Field(default="danielhincapie25@gmail.com", description="Correo de contacto o tutor")
    features: dict[str, float] = Field(
        default_factory=dict,
        description=(
            "Diccionario con variables del dataset UCI (36 variables). "
            "Cualquier variable omitida se completa automáticamente con la mediana del dataset."
        ),
    )


def classify_risk(dropout_prob: float) -> tuple[str, bool]:
    if dropout_prob >= 0.60:
        return "ALTO", True
    if dropout_prob >= 0.35:
        return "MEDIO", True
    return "BAJO", False


@app.get("/health")
def health():
    artifact = STATE["artifact"]
    metrics = STATE["metrics"]
    return {
        "status": "ok",
        "model_name": artifact["model_name"],
        "features_count": len(artifact["feature_names"]),
        "dataset_rows": metrics["dataset"]["rows"],
        "classes": artifact["classes"],
    }


@app.get("/metrics")
def get_metrics():
    return STATE["metrics"]


@app.get("/sample-students")
def get_sample_students():
    return STATE["artifact"]["sample_students"]


@app.post("/predict")
def predict(req: PredictRequest):
    artifact = STATE["artifact"]
    explainer = STATE["explainer"]
    feature_names: list[str] = artifact["feature_names"]
    medians: dict[str, float] = artifact["feature_medians"]
    labels_es: dict[str, str] = artifact["feature_labels_es"]
    classes: list[str] = artifact["classes"]
    dropout_idx: int = artifact["dropout_idx"]

    # Normalizar claves (quitar espacios extras)
    cleaned_input = {k.strip(): float(v) for k, v in req.features.items() if v is not None}

    row_values = {}
    provided_count = 0
    for col in feature_names:
        if col in cleaned_input:
            row_values[col] = cleaned_input[col]
            provided_count += 1
        else:
            row_values[col] = medians[col]

    X_one = pd.DataFrame([row_values], columns=feature_names)

    try:
        probas = artifact["model"].predict_proba(X_one)[0]
        pred_idx = int(np.argmax(probas))
        pred_class = classes[pred_idx]
        dropout_prob = float(probas[dropout_idx])
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error durante la inferencia: {exc}") from exc

    risk_level, requiere_alerta = classify_risk(dropout_prob)

    # Explicabilidad local SHAP para la clase Dropout
    shap_vals = explainer.shap_values(X_one)
    shap_dropout = train_model.extract_class_shap(shap_vals, dropout_idx)[0]

    abs_total = float(np.sum(np.abs(shap_dropout))) or 1.0
    contributions = []
    for feat, s_val in zip(feature_names, shap_dropout):
        s_float = float(s_val)
        contributions.append({
            "feature": feat,
            "label_es": labels_es.get(feat, feat),
            "value": round(float(row_values[feat]), 3),
            "shap_value": round(s_float, 4),
            "impact_pct": round(abs(s_float) / abs_total * 100.0, 1),
            "direction": "aumenta_riesgo" if s_float > 0 else "reduce_riesgo",
        })

    top_factors = sorted(contributions, key=lambda c: abs(c["shap_value"]), reverse=True)[:5]
    risk_drivers = [f for f in top_factors if f["direction"] == "aumenta_riesgo"]

    if risk_drivers:
        resumen_items = [
            f"{d['label_es']}={d['value']} (+{d['impact_pct']}% impacto)"
            for d in risk_drivers[:3]
        ]
        resumen_shap = "Principales factores de riesgo (SHAP): " + "; ".join(resumen_items)
    else:
        protective_items = [
            f"{f['label_es']}={f['value']} ({f['impact_pct']}% protector)"
            for f in top_factors[:3]
        ]
        resumen_shap = "Factores protectores dominantes (SHAP): " + "; ".join(protective_items)

    return {
        "codigo_estudiantil": req.codigo_estudiantil,
        "nombre_completo": req.nombre_completo,
        "carrera": req.carrera,
        "email": req.email,
        "model_used": artifact["model_name"],
        "features_provided": provided_count,
        "features_total": len(feature_names),
        "predicted_class": pred_class,
        "dropout_probability": round(dropout_prob, 4),
        "dropout_percentage": round(dropout_prob * 100.0, 2),
        "risk_level": risk_level,
        "requiere_alerta": requiere_alerta,
        "probabilities": {cls: round(float(p), 4) for cls, p in zip(classes, probas)},
        "resumen_shap": resumen_shap,
        "top_shap_factors": top_factors,
    }
