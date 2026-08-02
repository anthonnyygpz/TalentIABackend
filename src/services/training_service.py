"""
services/training_service.py
=============================
Lógica de negocio del entrenamiento XGBoost.
No sabe nada de HTTP ni de bases de datos — solo trabaja con DataFrames.
"""

import pandas as pd
import xgboost as xgb

from config.settings import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    XGB_PARAMS,
    XGB_NUM_BOOST_ROUND,
    XGB_MIN_TRAIN_SAMPLES,
)
from services import model_store


class TrainingError(Exception):
    """Error controlado durante el entrenamiento."""


class TrainingResult:
    """Resultado del entrenamiento empaquetado para la capa HTTP."""

    def __init__(
        self,
        n_train: int,
        class_distribution: dict,
        train_logloss: float,
    ):
        self.n_train = n_train
        self.class_distribution = class_distribution
        self.train_logloss = train_logloss

    def to_dict(self) -> dict:
        return {
            "message": "Modelo entrenado y guardado exitosamente",
            "registros_entrenamiento": self.n_train,
            "distribucion_clases": self.class_distribution,
            "train_logloss": round(self.train_logloss, 6),
            "num_boost_round": XGB_NUM_BOOST_ROUND,
            "modelo_guardado_en": "models/xgb_model.json",
        }


def train(raw_records: list[dict]) -> TrainingResult:
    """
    Entrena el modelo XGBoost con los registros proporcionados.

    Args:
        raw_records: Lista de dicts con los datos de empleados (del CSV).

    Returns:
        TrainingResult con métricas del entrenamiento.

    Raises:
        TrainingError: si los datos no son suficientes o faltan columnas.
    """
    df = pd.DataFrame(raw_records)
    df.columns = [c.lower() for c in df.columns]

    # Validar columnas requeridas
    required = FEATURE_COLUMNS + [TARGET_COLUMN]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise TrainingError(f"Columnas faltantes en los datos: {missing_cols}")

    # Filtrar solo registros con etiqueta conocida
    df_labeled = df[df[TARGET_COLUMN].notna()].copy()

    if len(df_labeled) < XGB_MIN_TRAIN_SAMPLES:
        raise TrainingError(
            f"Se necesitan al menos {XGB_MIN_TRAIN_SAMPLES} registros etiquetados. "
            f"Se encontraron: {len(df_labeled)}"
        )

    X_train = df_labeled[FEATURE_COLUMNS].fillna(0)
    y_train = df_labeled[TARGET_COLUMN].astype(int)

    dtrain = xgb.DMatrix(X_train, label=y_train, feature_names=FEATURE_COLUMNS)
    evals_result: dict = {}

    booster = xgb.train(
        params=XGB_PARAMS,
        dtrain=dtrain,
        num_boost_round=XGB_NUM_BOOST_ROUND,
        evals=[(dtrain, "train")],
        evals_result=evals_result,
        verbose_eval=False,
    )

    train_logloss: float = evals_result["train"]["logloss"][-1]

    # Persistir modelo
    meta = model_store.build_meta(
        feature_columns=FEATURE_COLUMNS,
        n_train=len(df_labeled),
        params=XGB_PARAMS,
        num_rounds=XGB_NUM_BOOST_ROUND,
        train_logloss=round(train_logloss, 6),
    )
    model_store.save(booster, meta)

    return TrainingResult(
        n_train=len(df_labeled),
        class_distribution={
            "no_abandono": int((y_train == 0).sum()),
            "abandono": int((y_train == 1).sum()),
        },
        train_logloss=train_logloss,
    )
