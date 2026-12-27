"""
services/prediction_service.py
================================
Lógica de negocio de inferencia XGBoost.
No sabe nada de HTTP — recibe datos, devuelve resultados.
"""

import pandas as pd
import xgboost as xgb
import numpy as np

from config.settings import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    ID_CANDIDATES,
    RISK_LOW_THRESHOLD,
    RISK_HIGH_THRESHOLD,
    ALLOWED_EMPLOYEE_FILE_EXTENSIONS,
)
from services import model_store


class PredictionError(Exception):
    """Error controlado durante la inferencia."""


class InvalidEmployeeFileError(Exception):
    """Error controlado al parsear el archivo de empleados (CSV/Excel)."""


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


def _file_extension(filename: str) -> str:
    return filename[filename.rfind(".") :].lower() if "." in filename else ""


def parse_employees_file(file_stream, filename: str) -> list[dict]:
    """
    Lee un archivo CSV o Excel y lo convierte en una lista de diccionarios,
    uno por empleado, lista para pasar a predict().

    Args:
        file_stream: objeto tipo archivo (binario) con el contenido subido.
            No se asume nada sobre su origen (Flask, un test, un script, etc.),
            solo que es legible por pandas.
        filename: nombre original del archivo, usado para detectar el formato
            por su extensión.

    Returns:
        Lista de dicts, uno por fila del archivo, con NaN reemplazado por None.

    Raises:
        InvalidEmployeeFileError: si el formato no es soportado, el archivo
        no se puede leer, o no contiene registros.
    """
    ext = _file_extension(filename or "")

    if ext not in ALLOWED_EMPLOYEE_FILE_EXTENSIONS:
        raise InvalidEmployeeFileError(
            f"Formato de archivo no soportado ('{ext or 'desconocido'}'). "
            "Usa .csv, .xlsx o .xls"
        )

    try:
        if ext == ".csv":
            df = pd.read_csv(file_stream)
        else:
            df = pd.read_excel(file_stream)
    except Exception as exc:
        raise InvalidEmployeeFileError(f"No se pudo leer el archivo: {exc}") from exc

    if df.empty:
        raise InvalidEmployeeFileError("El archivo no contiene registros de empleados")

    # Reemplaza NaN por None para que el resultado sea serializable a JSON
    df = df.where(pd.notnull(df), None)

    return df.to_dict(orient="records")


def _action_for_feature(feature: str) -> str:
    actions = {
        # --- Compensación ---
        "monthlyincome": "Revisar compensación salarial frente al mercado; es uno de los principales predictores de renuncia.",
        "dailyrate": "Auditar la tarifa diaria asignada al puesto; podría estar por debajo del promedio del rol.",
        "hourlyrate": "Comparar la tarifa por hora con el estándar de mercado para funciones similares.",
        "monthlyrate": "Revisar la estructura de compensación mensual; podría no ser competitiva.",
        "percentsalaryhike": "El último incremento salarial fue bajo; considerar revisión de sueldo o bono de retención.",
        # --- Carga y balance laboral ---
        "overtime": "Reducir horas extra; alto riesgo de burnout y fatiga.",
        "worklifebalance": "Explorar horarios flexibles o esquema remoto/híbrido para mejorar el balance vida-trabajo.",
        "businesstravel_travel_frequently": "Los viajes frecuentes están afectando su bienestar; evaluar reducir la carga de viaje o compensarla.",
        "businesstravel_travel_rarely": "Aunque los viajes son poco frecuentes, revisar si generan interrupciones inesperadas en su rutina.",
        # --- Satisfacción y clima ---
        "jobsatisfaction": "Programar una reunión 1-a-1 urgente para evaluar el clima laboral y las causas de insatisfacción.",
        "environmentsatisfaction": "Investigar el ambiente físico y social del área de trabajo; podría requerir mejoras.",
        "relationshipsatisfaction": "Evaluar la relación con compañeros y superior directo; posible conflicto interpersonal sin resolver.",
        "jobinvolvement": "Bajo involucramiento detectado; buscar formas de reforzar el sentido de pertenencia y propósito.",
        # --- Desarrollo y trayectoria de carrera ---
        "joblevel": "Nivel de puesto bajo respecto a su antigüedad; evaluar plan de carrera o ascenso.",
        "yearsatcompany": "Evaluar oportunidades de crecimiento o ascensos acordes a su antigüedad en la empresa.",
        "yearsincurrentrole": "Lleva mucho tiempo en el mismo rol sin cambios; considerar rotación interna o nuevos retos.",
        "yearssincelastpromotion": "Sin ascensos recientes; revisar elegibilidad para promoción o nuevas responsabilidades.",
        "yearswithcurrmanager": "Tiempo prolongado con el mismo gerente; verificar si la relación sigue siendo constructiva.",
        "trainingtimeslastyear": "Pocas capacitaciones recibidas en el último año; ofrecer más oportunidades de desarrollo.",
        "numcompaniesworked": "Historial con varias empresas previas; perfil con mayor propensión histórica a la rotación.",
        "performancerating": "Verificar si la calificación de desempeño refleja su contribución real; podría sentirse subvalorado.",
        # --- Departamento ---
        "department_research_and_development": "Departamento de I+D con alta rotación histórica; revisar carga de proyectos y reconocimiento técnico.",
        "department_sales": "Área de ventas con alta rotación histórica; revisar metas, comisiones y presión comercial.",
        # --- Rol ---
        "jobrole_human_resources": "Rol de RH con alta exposición a carga emocional; evaluar apoyo y distribución de tareas.",
        "jobrole_laboratory_technician": "Rol técnico de laboratorio; revisar condiciones de trabajo y reconocimiento.",
        "jobrole_manager": "Puesto gerencial con alta responsabilidad; evaluar carga de trabajo y respaldo desde dirección.",
        "jobrole_manufacturing_director": "Rol directivo de manufactura; revisar autonomía y recursos disponibles.",
        "jobrole_research_director": "Rol directivo de investigación; evaluar recursos y reconocimiento a su liderazgo técnico.",
        "jobrole_research_scientist": "Rol científico; verificar acceso a recursos de investigación y desarrollo profesional.",
        "jobrole_sales_executive": "Ejecutivo de ventas; revisar esquema de comisiones y metas asignadas.",
        "jobrole_sales_representative": "Representante de ventas; puesto con alta rotación típica, evaluar incentivos y soporte.",
    }
    return actions.get(feature.lower(), f"Evaluar impacto del factor: {feature}.")


def _recommendation(risk: str, top_feature: str | None = None) -> dict:
    config = {
        "Alto": {"message": "Atención urgente", "urgency_days": 3},
        "Medio": {"message": "Monitorear de cerca", "urgency_days": 14},
        "Bajo": {"message": "Situación estable", "urgency_days": None},
    }
    cfg = config[risk]

    return {
        "category": "risk" if risk == "Alto" else "monitor" if risk == "Medio" else "stable",
        "message": cfg["message"],
        "factor": top_feature if risk != "Bajo" else None,
        "actions": [_action_for_feature(top_feature)] if risk != "Bajo" and top_feature else [],
        "urgency_days": cfg["urgency_days"],
    }


def predict(employees: list[dict]) -> PredictionResult:
    """
    Ejecuta inferencia XGBoost sobre una lista de empleados, incluyendo
    análisis de contribución de características (SHAP).
    """
    booster = model_store.load()
    if booster is None:
        raise PredictionError(
            "No hay un modelo entrenado. Llama primero a POST /api/train"
        )

    df = pd.DataFrame(employees)
    df.columns = [c.lower() for c in df.columns]

    id_col = next((c for c in ID_CANDIDATES if c in df.columns), None)

    imputed = [c for c in FEATURE_COLUMNS if c not in df.columns]
    for col in imputed:
        df[col] = 0

    for col in df.columns:
        if col == TARGET_COLUMN:
            df = df.drop(columns=[TARGET_COLUMN])
            break

    for col in FEATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    dmatrix = xgb.DMatrix(df[FEATURE_COLUMNS], feature_names=FEATURE_COLUMNS)

    # Obtener probabilidades y contribuciones de características
    probabilities = booster.predict(dmatrix)
    contributions = booster.predict(dmatrix, pred_contribs=True)

    results = []
    for i, prob in enumerate(probabilities):
        prob_f = float(prob)
        risk = _classify_risk(prob_f)

        # Extraer la característica con mayor impacto positivo hacia el abandono (excluyendo el sesgo base final)
        contrib_row = contributions[i][:-1]
        top_feature_idx = np.argmax(contrib_row)
        top_feature_name = FEATURE_COLUMNS[top_feature_idx]

        entry: dict = {}
        if id_col:
            entry["id"] = str(df[id_col].iloc[i])

        entry["probabilidad_abandono"] = round(prob_f, 4)
        entry["probabilidad_abandono_pct"] = f"{prob_f:.1%}"
        entry["riesgo"] = risk
        entry["factor_critico"] = top_feature_name
        entry["recomendacion"] = _recommendation(risk, top_feature_name)

        results.append(entry)

    results.sort(key=lambda x: x["probabilidad_abandono"], reverse=True)
    return PredictionResult(results=results, imputed_columns=imputed)
