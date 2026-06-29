"""
services/upload_service.py
===========================
Lógica de negocio de carga inteligente de datos.
Detecta automáticamente si los datos son para entrenamiento o predicción.
"""

from config.settings import FEATURE_COLUMNS, TARGET_COLUMN
from repositories.employee_repository import EmployeeRepository
from services.prediction_service import predict, PredictionResult


class UploadResult:
    """Resultado empaquetado de la carga inteligente."""

    def __init__(
        self,
        mode: str,
        total: int,
        training: dict | None = None,
        prediction: dict | None = None,
    ):
        self.mode = mode
        self.total = total
        self.training = training
        self.prediction = prediction

    def to_dict(self) -> dict:
        response: dict = {
            "modo_detectado": self.mode,
            "total_recibidos": self.total,
        }
        if self.training:
            response["entrenamiento"] = self.training
        if self.prediction:
            response["prediccion"] = self.prediction
        return response


def _normalize(employee: dict) -> dict:
    """Normaliza las claves a minúsculas y convierte attrition a int."""
    record = {k.lower(): v for k, v in employee.items()}
    if TARGET_COLUMN in record and record[TARGET_COLUMN] is not None:
        try:
            record[TARGET_COLUMN] = int(record[TARGET_COLUMN])
        except (ValueError, TypeError):
            record[TARGET_COLUMN] = None
    return record


def _prepare_for_storage(record: dict) -> dict:
    """Completa features faltantes con 0 antes de guardar."""
    prepared = record.copy()
    for col in FEATURE_COLUMNS:
        if col not in prepared:
            prepared[col] = 0
    return prepared


def process_upload(employees: list[dict], mode: str = "auto") -> UploadResult:
    """
    Procesa la carga inteligente de datos.

    Args:
        employees: Lista de empleados (con o sin 'attrition').
        mode: 'auto' | 'entrenamiento' | 'prediccion'

    Returns:
        UploadResult con los resultados de cada operación.
    """
    repo = EmployeeRepository()
    normalized = [_normalize(e) for e in employees]

    # ── Clasificar registros ─────────────────────────────────────────────────
    if mode == "entrenamiento":
        to_save = normalized
        to_predict = []
    elif mode == "prediccion":
        to_save = []
        to_predict = normalized
    else:  # auto
        to_save = [e for e in normalized if e.get(TARGET_COLUMN) is not None]
        to_predict = [e for e in normalized if e.get(TARGET_COLUMN) is None]

    detected_mode = (
        mode if mode != "auto" else
        "entrenamiento" if not to_predict else
        "prediccion" if not to_save else
        "mixto"
    )

    training_result: dict | None = None
    prediction_result: dict | None = None

    # ── Guardar datos de entrenamiento ───────────────────────────────────────
    if to_save:
        prepared = [_prepare_for_storage(r) for r in to_save]
        saved, errors = repo.insert_many(prepared)
        training_result = {
            "registros_enviados": len(to_save),
            "registros_guardados_en_supabase": saved,
            "nota": (
                "✅ Guardados correctamente. Llama a POST /api/train para reentrenar."
                if not errors
                else "⚠️ Algunos registros no se pudieron guardar."
            ),
        }
        if errors:
            training_result["errores"] = errors

    # ── Predecir registros sin etiqueta ──────────────────────────────────────
    if to_predict:
        try:
            result: PredictionResult = predict(to_predict)
            prediction_result = result.to_dict(include_meta=True)
        except Exception as exc:
            prediction_result = {
                "error": str(exc),
                "registros_pendientes": len(to_predict),
            }

    return UploadResult(
        mode=detected_mode,
        total=len(employees),
        training=training_result,
        prediction=prediction_result,
    )
