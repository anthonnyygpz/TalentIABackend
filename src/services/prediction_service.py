"""
services/prediction_service.py
================================
Lógica de negocio de inferencia XGBoost.
No sabe nada de HTTP — recibe datos, devuelve resultados.
"""

import pandas as pd
import xgboost as xgb

from config.settings import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    ID_CANDIDATES,
    RISK_LOW_THRESHOLD,
    RISK_HIGH_THRESHOLD,
)
from services import model_store


class PredictionError(Exception):
    """Error controlado durante la inferencia."""


class PredictionResult:
    """Resultado de predicción para un conjunto de empleados."""

    def __init__(self, results: list[dict], imputed_columns: list[str]):
        self.results = results
        self.imputed_columns = imputed_columns

    def to_dict(self, include_meta: bool = True) -> dict:
        response: dict = {
            "total_evaluados": len(self.results),
            "resultados": self.results,
        }
        if self.imputed_columns:
            response["advertencias"] = [
                f"Columnas no enviadas → imputadas con 0: {self.imputed_columns}"
            ]
        if include_meta:
            meta = model_store.get_meta()
            response["modelo_entrenado_el"] = meta.get("trained_at", "desconocido")
        return response


def _classify_risk(prob: float) -> str:
    if prob < RISK_LOW_THRESHOLD:
        return "Bajo"
    if prob < RISK_HIGH_THRESHOLD:
        return "Medio"
    return "Alto"


def _recommendation(risk: str) -> str:
    return {
        "Alto": "⚠️ Requiere atención urgente",
        "Medio": "👀 Monitorear de cerca",
        "Bajo": "✅ Situación estable",
    }[risk]


def predict(employees: list[dict]) -> PredictionResult:
    """
    Ejecuta inferencia XGBoost sobre una lista de empleados.

    Args:
        employees: Lista de dicts con datos de empleados (sin necesidad de todos los features).

    Returns:
        PredictionResult ordenado de mayor a menor probabilidad de abandono.

    Raises:
        PredictionError: si no hay modelo entrenado.
    """
    booster = model_store.load()
    if booster is None:
        raise PredictionError(
            "No hay un modelo entrenado. Llama primero a POST /api/train"
        )

    df = pd.DataFrame(employees)
    df.columns = [c.lower() for c in df.columns]

    # Detectar columna de identificador
    id_col = next((c for c in ID_CANDIDATES if c in df.columns), None)

    # Imputar features faltantes con 0
    imputed = [c for c in FEATURE_COLUMNS if c not in df.columns]
    for col in imputed:
        df[col] = 0

    # Ignorar attrition si viene en los datos
    for col in df.columns:
        if col == TARGET_COLUMN:
            df = df.drop(columns=[TARGET_COLUMN])
            break

    # Forzar numérico
    for col in FEATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    dmatrix = xgb.DMatrix(df[FEATURE_COLUMNS], feature_names=FEATURE_COLUMNS)
    probabilities = booster.predict(dmatrix)

    results = []
    for i, prob in enumerate(probabilities):
        prob_f = float(prob)
        risk = _classify_risk(prob_f)
        entry: dict = {}
        if id_col:
            entry["id"] = str(df[id_col].iloc[i])
        entry["probabilidad_abandono"] = round(prob_f, 4)
        entry["probabilidad_abandono_pct"] = f"{prob_f:.1%}"
        entry["riesgo"] = risk
        entry["recomendacion"] = _recommendation(risk)
        results.append(entry)

    results.sort(key=lambda x: x["probabilidad_abandono"], reverse=True)
    return PredictionResult(results=results, imputed_columns=imputed)
