"""
app/routes/train_routes.py
===========================
POST /api/train

Solo maneja HTTP: parsea request, llama al servicio, devuelve respuesta.
Toda la lógica de negocio vive en services/training_service.py.
"""

from core.api_response import api_response
from flask import Blueprint, request

from repositories.employee_repository import EmployeeRepository
from services.training_service import train, TrainingError

bp = Blueprint("train", __name__)


@bp.post("/train")
def train_model():
    """
    Descarga todos los empleados de Supabase, entrena XGBoost y persiste el modelo.
    """
    if "file" not in request.files:
        return api_response(success=False, error="No se encontro el archivo", code=400)

    file = request.files["file"]
    filename = file.filename

    if not file or not filename:
        return api_response(error="El archivo no tiene nombre", code=400)

    assert file.filename is not None

    try:
        repo = EmployeeRepository()
        records = []

        if file.filename.lower().endswith(".csv"):
            content = file.read().decode("utf-8")
            records = repo.fetch_all(content)
        else:
            return api_response(error="El archivo debe ser un CSV", code=400)

        if not records:
            return api_response(error="No se encontraron datos en Supabase", code=404)

        result = train(records)
        return api_response(data=result.to_dict(), code=200)

    except TrainingError as exc:
        return api_response(error=str(exc), code=422)
    except Exception as exc:
        return api_response(error=f"Error inesperado: {exc}", code=500)
