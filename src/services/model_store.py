"""
services/model_store.py
========================
Servicio de persistencia del modelo XGBoost.
Gestiona el ciclo de vida del modelo: guardar, cargar y limpiar.
Opera como singleton en memoria para evitar lecturas repetidas de disco.
"""

import json
import os
from datetime import datetime, timezone

import xgboost as xgb

from config.settings import MODELS_DIR, MODEL_PATH, MODEL_META_PATH

# ── Singleton en memoria ──────────────────────────────────────────────────────
_model: xgb.Booster | None = None
_meta: dict = {}


def _ensure_models_dir() -> None:
    os.makedirs(MODELS_DIR, exist_ok=True)


# ── API pública ───────────────────────────────────────────────────────────────

def save(booster: xgb.Booster, meta: dict) -> None:
    """Persiste el modelo y metadata en disco; actualiza el singleton."""
    global _model, _meta
    _ensure_models_dir()
    booster.save_model(MODEL_PATH)
    with open(MODEL_META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    _model = booster
    _meta = meta


def load() -> xgb.Booster | None:
    """Devuelve el modelo desde memoria; si no está, lo carga desde disco."""
    global _model
    if _model is not None:
        return _model
    if not os.path.exists(MODEL_PATH):
        return None
    booster = xgb.Booster()
    booster.load_model(MODEL_PATH)
    _model = booster
    return _model


def get_meta() -> dict:
    """Devuelve la metadata del modelo (memoria → disco)."""
    global _meta
    if _meta:
        return _meta
    if not os.path.exists(MODEL_META_PATH):
        return {}
    with open(MODEL_META_PATH, "r", encoding="utf-8") as f:
        _meta = json.load(f)
    return _meta


def exists() -> bool:
    """Indica si hay un modelo persistido en disco."""
    return os.path.exists(MODEL_PATH)


def delete() -> list[str]:
    """Elimina modelo y metadata del disco; limpia el singleton."""
    global _model, _meta
    removed: list[str] = []
    for path, name in [(MODEL_PATH, "xgb_model.json"), (MODEL_META_PATH, "model_meta.json")]:
        if os.path.exists(path):
            os.remove(path)
            removed.append(name)
    _model = None
    _meta = {}
    return removed


def build_meta(
    feature_columns: list[str],
    n_train: int,
    params: dict,
    num_rounds: int,
    train_logloss: float | None = None,
) -> dict:
    """Construye el diccionario de metadata."""
    return {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "feature_columns": feature_columns,
        "n_train_samples": n_train,
        "xgb_params": params,
        "num_boost_round": num_rounds,
        "train_logloss": train_logloss,
    }
