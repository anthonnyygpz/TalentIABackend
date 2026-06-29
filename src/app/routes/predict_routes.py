"""
app/routes/predict_routes.py
==============================
POST /api/predict

Recibe JSON con lista de empleados, devuelve probabilidades de abandono.
"""

from flask import Blueprint, request, jsonify

from services.prediction_service import predict, PredictionError
from services import model_store

bp = Blueprint("predict", __name__)


@bp.post("/predict")
def predict_attrition():
    """
    Predice la probabilidad de abandono de empleados enviados en el body.

    Body:
        { "empleados": [ { ...datos... } ] }
    """
    if not model_store.exists():
        return jsonify({
            "error": "No hay modelo entrenado. Llama primero a POST /api/train"
        }), 409

    body = request.get_json(silent=True)
    if not body or "empleados" not in body:
        return jsonify({
            "error": "El body debe contener la clave 'empleados' con una lista de empleados"
        }), 400

    employees = body["empleados"]
    if not isinstance(employees, list) or len(employees) == 0:
        return jsonify({"error": "'empleados' debe ser una lista no vacía"}), 400

    try:
        result = predict(employees)
        return jsonify(result.to_dict()), 200
    except PredictionError as exc:
        return jsonify({"error": str(exc)}), 409
    except Exception as exc:
        return jsonify({"error": f"Error inesperado: {exc}"}), 500
