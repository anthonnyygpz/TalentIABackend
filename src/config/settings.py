"""
config/settings.py
==================
Fuente única de configuración del proyecto.
Todas las constantes y variables de entorno se leen AQUÍ.
Ningún otro módulo debe llamar a os.getenv() directamente.
"""

import os
from dotenv import load_dotenv

load_dotenv()


# ── Envorinment ─────────────────────────────────────────────────────────────────
SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise EnvironmentError(
        "Faltan variables de entorno SUPABASE_URL y/o SUPABASE_KEY. "
        "Revisa tu archivo .env"
    )

# ── Tabla de Supabase ─────────────────────────────────────────────────────────
EMPLOYEES_TABLE: str = "empleados_limpios"

# ── Rutas del modelo ──────────────────────────────────────────────────────────
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR: str = os.path.join(_BASE_DIR, "..", "models")
MODEL_PATH: str = os.path.join(MODELS_DIR, "xgb_model.json")
MODEL_META_PATH: str = os.path.join(MODELS_DIR, "model_meta.json")

# ── Flask ─────────────────────────────────────────────────────────────────────
FLASK_DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"
CACHE_TYPE: str = "SimpleCache"
CACHE_DEFAULT_TIMEOUT: int = 1800

# ── XGBoost ──────────────────────────────────────────────────────────────────
XGB_PARAMS: dict = {
    "objective": "binary:logistic",
    "max_depth": 4,
    "eta": 0.1,
    "eval_metric": "logloss",
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "seed": 42,
}
XGB_NUM_BOOST_ROUND: int = 100
XGB_MIN_TRAIN_SAMPLES: int = 1000

# ── Features del modelo ───────────────────────────────────────────────────────
FEATURE_COLUMNS: list[str] = [
    "dailyrate",
    "environmentsatisfaction",
    "hourlyrate",
    "jobinvolvement",
    "joblevel",
    "jobsatisfaction",
    "monthlyincome",
    "monthlyrate",
    "numcompaniesworked",
    "overtime",
    "percentsalaryhike",
    "performancerating",
    "relationshipsatisfaction",
    "trainingtimeslastyear",
    "worklifebalance",
    "yearsatcompany",
    "yearsincurrentrole",
    "yearssincelastpromotion",
    "yearswithcurrmanager",
    "businesstravel_travel_frequently",
    "businesstravel_travel_rarely",
    "department_research_and_development",
    "department_sales",
    "jobrole_human_resources",
    "jobrole_laboratory_technician",
    "jobrole_manager",
    "jobrole_manufacturing_director",
    "jobrole_research_director",
    "jobrole_research_scientist",
    "jobrole_sales_executive",
    "jobrole_sales_representative",
]
TARGET_COLUMN: str = "attrition"
ID_CANDIDATES: list[str] = ["id", "id_empleado", "employee_id"]

# ── Umbrales de riesgo ────────────────────────────────────────────────────────
RISK_LOW_THRESHOLD: float = 0.30
RISK_HIGH_THRESHOLD: float = 0.60

ALLOWED_EMPLOYEE_FILE_EXTENSIONS = {".csv", ".xlsx", ".xls"}
