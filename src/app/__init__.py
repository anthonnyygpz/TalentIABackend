"""
app/__init__.py
===============
Application Factory — crea y configura la app Flask.
Registra todos los blueprints bajo el prefijo /api.
"""

from flask import Flask
from flask_cors import CORS

from config.settings import CACHE_TYPE, CACHE_DEFAULT_TIMEOUT
from core.extensions import cache
from app.routes.train_routes import bp as train_bp
from app.routes.predict_routes import bp as predict_bp
from app.routes.upload_routes import bp as upload_bp
from app.routes.model_routes import bp as model_bp
from app.routes.template import bp as template_bp


def create_app() -> Flask:
    """
    Application Factory.
    Crea la instancia Flask, configura extensiones y registra blueprints.
    """
    flask_app = Flask(__name__)

    # ── Configuración ─────────────────────────────────────────────────────────
    flask_app.config["CACHE_TYPE"] = CACHE_TYPE
    flask_app.config["CACHE_DEFAULT_TIMEOUT"] = CACHE_DEFAULT_TIMEOUT

    # ── Extensiones ───────────────────────────────────────────────────────────
    cache.init_app(flask_app)
    CORS(
        flask_app,
        resources={
            r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}
        },
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    )

    # ── Blueprints ────────────────────────────────────────────────────────────
    flask_app.register_blueprint(train_bp, url_prefix="/api")
    flask_app.register_blueprint(predict_bp, url_prefix="/api")
    flask_app.register_blueprint(upload_bp, url_prefix="/api")
    flask_app.register_blueprint(model_bp, url_prefix="/api")
    flask_app.register_blueprint(template_bp, url_prefix="/api")

    # ── Health check ──────────────────────────────────────────────────────────
    @flask_app.get("/")
    def health():
        return {
            "app": "Flask XGBoost Attrition API",
            "version": "3.0.0",
            "status": "ok",
            "endpoints": {
                "POST /api/train": "Entrena el modelo con datos de Supabase",
                "POST /api/data/upload": "Carga datos: guarda en Supabase (entrenamiento) o predice",
                "POST /api/predict": "Predice abandono para empleados dados en el body",
                "GET  /api/model/status": "Estado e información del modelo entrenado",
                "GET  /api/template": "Descarga un template de los datos que se ocuapan para entrenar o predecir el modelo.",
                "DELETE /api/model/reset": "Elimina el modelo para reentrenar desde cero",
            },
        }, 200

    return flask_app
