"""
app/routes/upload_routes.py
============================
POST /api/data/upload

Carga inteligente de datos: omite los que tienen 'attrition' (guardado deshabilitado),
predice si no tienen 'attrition', o ambos si la lista es mixta.
"""

from flask import Blueprint, request, jsonify

from services.upload_service import process_upload

bp = Blueprint("upload", __name__)

VALID_MODES = {"auto", "entrenamiento", "prediccion"}


@bp.post("/data/upload")
def upload_data():
    """
    Carga inteligente de empleados.

    Body:
        {
          "modo": "auto",          ← opcional: 'auto' | 'entrenamiento' | 'prediccion'
          "empleados": [ {...} ]
        }
    """
    body = request.get_json(silent=True)

    if not body or "empleados" not in body:
        return jsonify({
            "error": "El body debe contener la clave 'empleados' con una lista"
        }), 400

    employees = body.get("empleados", [])
    mode = body.get("modo", "auto").lower()

    if not isinstance(employees, list) or len(employees) == 0:
        return jsonify({"error": "'empleados' debe ser una lista no vacía"}), 400

    if mode not in VALID_MODES:
        return jsonify({
            "error": f"Modo inválido: '{mode}'. Valores válidos: {sorted(VALID_MODES)}"
        }), 400

    try:
        result = process_upload(employees=employees, mode=mode)
        return jsonify(result.to_dict()), 200
    except Exception as exc:
        return jsonify({"error": f"Error inesperado: {exc}"}), 500
