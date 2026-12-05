"""
Entrenamiento, comparación y explicabilidad (SHAP) para Predicción Temprana
de la Deserción y Éxito Académico Universitario (UTP - Automatizaciones y Low-Code).

Dataset: UCI Machine Learning Repository (ID 697, DOI: 10.24432/C5MC89)
Predict Students' Dropout and Academic Success (4.424 registros, 36 variables).
"""

import json
import os
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "data.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

FEATURE_LABELS_ES = {
    "Marital status": "Estado civil",
    "Application mode": "Modalidad de inscripción",
    "Application order": "Orden de preferencia del programa",
    "Course": "Programa académico",
    "Daytime/evening attendance": "Jornada (diurna/nocturna)",
    "Previous qualification": "Titulación previa",
    "Previous qualification (grade)": "Nota de titulación previa",
    "Nacionality": "Nacionalidad",
    "Mother's qualification": "Nivel educativo de la madre",
    "Father's qualification": "Nivel educativo del padre",
    "Mother's occupation": "Ocupación de la madre",
    "Father's occupation": "Ocupación del padre",
    "Admission grade": "Puntaje de admisión",
    "Displaced": "Movilidad geográfica / Desplazado",
    "Educational special needs": "Necesidades educativas especiales",
    "Debtor": "Estado deudor / Mora financiera",
    "Tuition fees up to date": "Pagos de matrícula al día",
    "Gender": "Género",
    "Scholarship holder": "Beneficiario de beca",
    "Age at enrollment": "Edad al ingreso",
    "International": "Estudiante internacional",
    "Curricular units 1st sem (credited)": "Créditos homologados 1er sem.",
    "Curricular units 1st sem (enrolled)": "Materias matriculadas 1er sem.",
    "Curricular units 1st sem (evaluations)": "Evaluaciones presentadas 1er sem.",
    "Curricular units 1st sem (approved)": "Materias aprobadas 1er sem.",
    "Curricular units 1st sem (grade)": "Promedio de notas 1er sem.",
    "Curricular units 1st sem (without evaluations)": "Materias sin evaluación 1er sem.",
    "Curricular units 2nd sem (credited)": "Créditos homologados 2do sem.",
    "Curricular units 2nd sem (enrolled)": "Materias matriculadas 2do sem.",
    "Curricular units 2nd sem (evaluations)": "Evaluaciones presentadas 2do sem.",
    "Curricular units 2nd sem (approved)": "Materias aprobadas 2do sem.",
    "Curricular units 2nd sem (grade)": "Promedio de notas 2do sem.",
    "Curricular units 2nd sem (without evaluations)": "Materias sin evaluación 2do sem.",
    "Unemployment rate": "Tasa de desempleo regional",
    "Inflation rate": "Tasa de inflación nacional",
    "GDP": "Variación del PIB",
}


def extract_class_shap(shap_vals, class_idx: int) -> np.ndarray:
    """Normaliza salida de TreeExplainer en SHAP (lista o array 3D) a matriz 2D (n_samples, n_features)."""
    if isinstance(shap_vals, list):
        return np.asarray(shap_vals[class_idx])
    arr = np.asarray(shap_vals)
    if arr.ndim == 3:
        return arr[:, :, class_idx]
    return arr


def evaluate_model(name: str, model, X_test: pd.DataFrame, y_test: np.ndarray, dropout_idx: int, classes: list[str]) -> dict:
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)

    recall_dropout = float(recall_score(y_test == dropout_idx, y_pred == dropout_idx))
    precision_dropout = float(precision_score(y_test == dropout_idx, y_pred == dropout_idx))
    f1_dropout = float(f1_score(y_test == dropout_idx, y_pred == dropout_idx))
    f1_macro = float(f1_score(y_test, y_pred, average="macro"))
    f1_weighted = float(f1_score(y_test, y_pred, average="weighted"))
    roc_auc_macro = float(roc_auc_score(y_test, y_proba, multi_class="ovr", average="macro"))
    roc_auc_dropout = float(roc_auc_score((y_test == dropout_idx).astype(int), y_proba[:, dropout_idx]))
    cm = confusion_matrix(y_test, y_pred).tolist()
    report = classification_report(y_test, y_pred, target_names=classes, output_dict=True)

    return {
        "model": name,
        "recall_dropout": round(recall_dropout, 4),
        "precision_dropout": round(precision_dropout, 4),
        "f1_dropout": round(f1_dropout, 4),
        "f1_macro": round(f1_macro, 4),
        "f1_weighted": round(f1_weighted, 4),
        "roc_auc_macro": round(roc_auc_macro, 4),
        "roc_auc_dropout": round(roc_auc_dropout, 4),
        "confusion_matrix": cm,
        "classification_report": report,
    }


def save_charts(results: list[dict], best_result: dict, classes: list[str], top_shap: list[dict]) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")

    # 1. Comparación de Modelos
    models = [r["model"] for r in results]
    x = np.arange(len(models))
    width = 0.25

    fig, ax = plt.subplots(figsize=(9, 5))
    b1 = ax.bar(x - width, [r["recall_dropout"] for r in results], width, label="Recall (Dropout)", color="#D9534F")
    b2 = ax.bar(x, [r["f1_macro"] for r in results], width, label="F1-Score Macro", color="#0275D8")
    b3 = ax.bar(x + width, [r["roc_auc_macro"] for r in results], width, label="ROC-AUC Macro", color="#5CB85C")

    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Puntaje (0 - 1)")
    ax.set_title("Comparación de Modelos — Predicción de Deserción Universitaria (UTP)")
    ax.set_xticks(x)
    ax.set_xticklabels(models)
    ax.legend(loc="lower right")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.3f}", (bar.get_x() + bar.get_width() / 2, h),
                        ha="center", va="bottom", fontsize=9, xytext=(0, 3), textcoords="offset points")
    plt.tight_layout()
    plt.savefig(ARTIFACTS_DIR / "model_comparison.png", dpi=150)
    plt.close()

    # 2. Matriz de Confusión del Modelo Ganador
    cm = np.asarray(best_result["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
    ax.figure.colorbar(im, ax=ax)
    ax.set(
        xticks=np.arange(len(classes)),
        yticks=np.arange(len(classes)),
        xticklabels=classes,
        yticklabels=classes,
        ylabel="Clase Real",
        xlabel="Clase Predicha",
        title=f"Matriz de Confusión — {best_result['model']} (Test 20%)",
    )
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, f"{cm[i, j]}", ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "black", fontsize=11, fontweight="bold")
    plt.tight_layout()
    plt.savefig(ARTIFACTS_DIR / "confusion_matrix_dropout.png", dpi=150)
    plt.close()

    # 3. Importancia Global SHAP (Clase Dropout)
    top12 = top_shap[:12][::-1]
    labels = [item["label_es"] for item in top12]
    vals = [item["mean_abs_shap"] for item in top12]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(labels, vals, color="#C0392B")
    ax.set_xlabel("Impacto Medio Absoluto |SHAP| sobre Riesgo de Deserción (Dropout)")
    ax.set_title(f"Top 12 Factores Explicativos (SHAP) — {best_result['model']}")
    for bar in bars:
        w = bar.get_width()
        ax.annotate(f"{w:.3f}", (w, bar.get_y() + bar.get_height() / 2),
                    va="center", ha="left", fontsize=9, xytext=(4, 0), textcoords="offset points")
    plt.tight_layout()
    plt.savefig(ARTIFACTS_DIR / "shap_feature_importance.png", dpi=150)
    plt.close()


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"No se encontró el dataset en {DATA_PATH}")

    df = pd.read_csv(DATA_PATH, sep=";", encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]

    assert "Target" in df.columns, "No se encontró la columna Target"
    null_count = int(df.isna().sum().sum())
    print(f"Dataset cargado: {df.shape[0]} registros, {df.shape[1] - 1} variables predictoras, {null_count} nulos.")

    X = df.drop(columns=["Target"])
    y_raw = df["Target"].astype(str).str.strip()

    le = LabelEncoder()
    y = le.fit_transform(y_raw)
    classes = list(le.classes_)  # ['Dropout', 'Enrolled', 'Graduate']
    dropout_idx = classes.index("Dropout")

    class_counts = {cls: int((y_raw == cls).sum()) for cls in classes}
    print(f"Distribución de clases: {class_counts}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    # 1. Regresión Logística (Baseline)
    lr_model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1500, class_weight="balanced", random_state=42)),
    ])
    lr_model.fit(X_train, y_train)

    # 2. Random Forest (Referencia robusta)
    rf_model = RandomForestClassifier(
        n_estimators=350,
        max_depth=16,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    rf_model.fit(X_train, y_train)

    # 3. XGBoost (Optimizado para sensibilidad en Dropout)
    sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)
    # Refuerzo ligero sobre la clase prioritaria Dropout (1.20x) para maximizar Recall sin sacrificar F1
    sample_weights = np.where(y_train == dropout_idx, sample_weights * 1.20, sample_weights)

    xgb_model = XGBClassifier(
        n_estimators=320,
        max_depth=5,
        learning_rate=0.045,
        subsample=0.85,
        colsample_bytree=0.85,
        reg_lambda=1.5,
        objective="multi:softprob",
        num_class=len(classes),
        eval_metric="mlogloss",
        random_state=42,
        n_jobs=-1,
    )
    xgb_model.fit(X_train, y_train, sample_weight=sample_weights)

    trained_models = {
        "Regresión Logística": lr_model,
        "Random Forest": rf_model,
        "XGBoost": xgb_model,
    }

    results = []
    for name, mdl in trained_models.items():
        res = evaluate_model(name, mdl, X_test, y_test, dropout_idx, classes)
        results.append(res)
        print(
            f"[{name}] Recall(Dropout)={res['recall_dropout']:.4f} | "
            f"F1-Macro={res['f1_macro']:.4f} | ROC-AUC={res['roc_auc_macro']:.4f}"
        )

    # Seleccionar el mejor modelo de árboles (Random Forest vs XGBoost) ponderando Recall Dropout + F1 Macro + ROC-AUC
    tree_results = [r for r in results if r["model"] in ("Random Forest", "XGBoost")]
    best_result = max(
        tree_results,
        key=lambda r: 0.45 * r["recall_dropout"] + 0.30 * r["f1_macro"] + 0.25 * r["roc_auc_macro"],
    )
    best_name = best_result["model"]
    best_model = trained_models[best_name]
    print(f"\n>>> Modelo seleccionado para producción y SHAP: {best_name}")

    # Explicabilidad SHAP (TreeExplainer) para la clase Dropout
    explainer = shap.TreeExplainer(best_model)
    shap_values_test = explainer.shap_values(X_test)
    shap_dropout = extract_class_shap(shap_values_test, dropout_idx)
    mean_abs_shap = np.abs(shap_dropout).mean(axis=0)

    feature_names = list(X.columns)
    shap_ranking = sorted(
        [
            {
                "feature": feat,
                "label_es": FEATURE_LABELS_ES.get(feat, feat),
                "mean_abs_shap": round(float(val), 5),
            }
            for feat, val in zip(feature_names, mean_abs_shap)
        ],
        key=lambda d: d["mean_abs_shap"],
        reverse=True,
    )

    # Extraer 3 perfiles reales representativos del conjunto de prueba para pruebas rápidas en n8n/API
    probas_test = best_model.predict_proba(X_test)[:, dropout_idx]
    high_idx = int(np.argmax(probas_test))
    low_idx = int(np.argmin(probas_test))
    med_idx = int(np.argmin(np.abs(probas_test - 0.50)))

    def row_to_sample(idx: int, tag: str, nombre: str, codigo: str) -> dict:
        row = X_test.iloc[idx].to_dict()
        clean_row = {k: (int(v) if float(v).is_integer() else round(float(v), 3)) for k, v in row.items()}
        return {
            "perfil": tag,
            "codigo_estudiantil": codigo,
            "nombre_completo": nombre,
            "carrera": "Ingeniería de Sistemas y Computación",
            "email": "danielhincapie25@gmail.com",
            "clase_real_dataset": classes[int(y_test[idx])],
            "features": clean_row,
        }

    sample_students = {
        "alto_riesgo": row_to_sample(high_idx, "alto_riesgo", "Camila Gómez Torres", "UTP-2026-0142"),
        "riesgo_medio": row_to_sample(med_idx, "riesgo_medio", "Mateo Ospina Ríos", "UTP-2026-0289"),
        "bajo_riesgo": row_to_sample(low_idx, "bajo_riesgo", "Alejandro Restrepo Gil", "UTP-2026-0019"),
    }

    feature_medians = {
        col: float(X[col].median()) for col in feature_names
    }

    artifact = {
        "model": best_model,
        "model_name": best_name,
        "feature_names": feature_names,
        "feature_medians": feature_medians,
        "feature_labels_es": FEATURE_LABELS_ES,
        "classes": classes,
        "dropout_idx": dropout_idx,
        "sample_students": sample_students,
    }
    joblib.dump(artifact, ARTIFACTS_DIR / "model_artifact.joblib")

    report_payload = {
        "dataset": {
            "name": "Predict Students' Dropout and Academic Success",
            "source": "UCI Machine Learning Repository (ID 697)",
            "doi": "10.24432/C5MC89",
            "rows": int(df.shape[0]),
            "features": int(len(feature_names)),
            "null_values": null_count,
            "class_distribution": class_counts,
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
        },
        "selected_model": best_name,
        "models_comparison": [
            {k: v for k, v in r.items() if k != "classification_report"}
            for r in results
        ],
        "top_shap_features_dropout": shap_ranking[:15],
    }

    with open(ARTIFACTS_DIR / "metrics_report.json", "w", encoding="utf-8") as f:
        json.dump(report_payload, f, indent=2, ensure_ascii=False)

    save_charts(results, best_result, classes, shap_ranking)
    print(f"Artefactos guardados en {ARTIFACTS_DIR}")


if __name__ == "__main__":
    main()
