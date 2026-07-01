"""
app/routes/train_routes.py
===========================
POST /api/train

Solo maneja HTTP: parsea request, llama al servicio, devuelve respuesta.
Toda la lógica de negocio vive en services/training_service.py.
"""

from flask import Blueprint, jsonify, request

from repositories.employee_repository import EmployeeRepository
from services.training_service import train, TrainingError

bp = Blueprint("train", __name__)


@bp.post("/train")
def train_model():
    """
    Descarga todos los empleados de Supabase, entrena XGBoost y persiste el modelo.
    """
    if "file" not in request.files:
        return jsonify({"error": "No se encontro el archivo"}), 400

    file = request.files["file"]
    filename = file.filename

    if not file or not filename:
        return jsonify({"error": "El archivo no tiene nombre"}), 400

    assert file.filename is not None

    try:
        repo = EmployeeRepository()
        records = []

        if file.filename.lower().endswith(".csv"):
            content = file.read().decode("utf-8")
            records = repo.fetch_all(content)
        else:
            return jsonify({"error": "El archivo debe ser un CSV"}), 400

        if not records:
            return jsonify({"error": "No se encontraron datos en Supabase"}), 404

        result = train(records)
        return jsonify(result.to_dict()), 200

    except TrainingError as exc:
        return jsonify({"error": str(exc)}), 422
    except Exception as exc:
        return jsonify({"error": f"Error inesperado: {exc}"}), 500
