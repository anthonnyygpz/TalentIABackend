"""
app/routes/model_routes.py
===========================
GET    /api/model/status  → Info del modelo entrenado
DELETE /api/model/reset   → Elimina el modelo del disco
"""

from flask import Blueprint, jsonify

from services import model_store

bp = Blueprint("model", __name__)


@bp.get("/model/status")
def model_status():
    """Devuelve el estado e información del modelo entrenado."""
    if not model_store.exists():
        return jsonify({
            "entrenado": False,
            "mensaje": "No hay modelo entrenado. Llama a POST /api/train.",
        }), 200

    meta = model_store.get_meta()
    return jsonify({
        "entrenado": True,
        "entrenado_el": meta.get("trained_at"),
        "registros_de_entrenamiento": meta.get("n_train_samples"),
        "num_boost_round": meta.get("num_boost_round"),
        "train_logloss": meta.get("train_logloss"),
        "hiperparametros": meta.get("xgb_params"),
        "total_features": len(meta.get("feature_columns", [])),
        "features": meta.get("feature_columns"),
        "archivo_modelo": "models/xgb_model.json",
    }), 200


@bp.delete("/model/reset")
def model_reset():
    """Elimina el modelo del disco para permitir un reentrenamiento limpio."""
    removed = model_store.delete()

    if not removed:
        return jsonify({"mensaje": "No había ningún modelo guardado"}), 200

    return jsonify({
        "mensaje": "Modelo eliminado. Llama a POST /api/train para reentrenar.",
        "archivos_eliminados": removed,
    }), 200
