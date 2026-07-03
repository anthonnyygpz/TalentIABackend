"""
app/routes/predict_routes.py
==============================
POST /api/predict
Recibe un archivo CSV o Excel (multipart/form-data, campo "archivo") con los
datos de los empleados y devuelve probabilidades de abandono.
"""

from core.api_response import api_response
from flask import Blueprint, request

from services.prediction_service import (
    predict,
    parse_employees_file,
    PredictionError,
    InvalidEmployeeFileError,
)
from services import model_store

bp = Blueprint("predict", __name__)


@bp.post("/predict")
def predict_attrition():
    """
    Predice la probabilidad de abandono de empleados a partir de un archivo
    CSV o Excel enviado como multipart/form-data en el campo "archivo".
    """
    if not model_store.exists():
        return api_response(
            error="No hay modelo entrenado. Llama primero a POST /api/train", code=409
        )

    if "file" not in request.files:
        return api_response(
            error="Debes enviar un archivo CSV o Excel en el campo 'archivo'", code=400
        )

    file_storage = request.files["file"]
    filename = file_storage.filename if file_storage else None

    if not filename:
        return api_response(error="No se seleccionó ningún archivo", code=400)

    try:
        employees = parse_employees_file(file_storage.stream, filename)
    except InvalidEmployeeFileError as exc:
        return api_response(error=str(exc), code=400)

    if not isinstance(employees, list) or len(employees) == 0:
        return api_response(
            error="El archivo no contiene una lista válida de empleados", code=400
        )

    try:
        result = predict(employees)
        return api_response(data=result.to_dict(), code=200)
    except PredictionError as exc:
        return api_response(error=str(exc), code=409)
    except Exception as exc:
        return api_response(error=f"Error inesperado: {exc}", code=500)
