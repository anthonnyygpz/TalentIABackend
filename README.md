# Flask XGBoost Attrition API

API REST para predecir la probabilidad de abandono laboral de empleados, usando XGBoost entrenado con datos almacenados en Supabase.

---

## Arquitectura

```
flask_prediction/
├── models/                        # Modelo entrenado (generado en runtime, no en git)
│   └── xgb_model.json
│
└── src/
    ├── main.py                    # Punto de entrada
    │
    ├── config/
    │   └── settings.py            # ★ Única fuente de configuración y constantes
    │
    ├── repositories/
    │   └── employee_repository.py # ★ Único punto de acceso a Supabase
    │
    ├── services/
    │   ├── model_store.py         # Persistencia del modelo (singleton)
    │   ├── training_service.py    # Lógica de entrenamiento XGBoost
    │   ├── prediction_service.py  # Lógica de inferencia XGBoost
    │   └── upload_service.py      # Orquestador de carga inteligente
    │
    ├── app/
    │   ├── __init__.py            # Application Factory
    │   └── routes/
    │       ├── train_routes.py    # POST /api/train
    │       ├── upload_routes.py   # POST /api/data/upload
    │       ├── predict_routes.py  # POST /api/predict
    │       └── model_routes.py    # GET+DELETE /api/model
    │
    └── core/
        └── extensions.py          # Extensiones Flask (cache)
```

### Capas y responsabilidades

| Capa | Directorio | Responsabilidad |
|---|---|---|
| **Presentación** | `app/routes/` | Solo HTTP: parsear request y devolver respuesta |
| **Negocio** | `services/` | Lógica de entrenamiento, predicción y carga |
| **Datos** | `repositories/` | Acceso exclusivo a Supabase |
| **Config** | `config/` | Variables de entorno y constantes del modelo |

---

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/train` | Entrena XGBoost con datos de Supabase y guarda el modelo |
| `POST` | `/api/data/upload` | Carga inteligente: guarda en Supabase o predice según si tiene `attrition` |
| `POST` | `/api/predict` | Predice probabilidad de abandono para empleados enviados en el body |
| `GET` | `/api/model/status` | Información del modelo entrenado (fecha, métricas, features) |
| `DELETE` | `/api/model/reset` | Elimina el modelo del disco para reentrenar desde cero |

---

## Flujo de uso

```
1. POST /api/train              → Entrena el modelo
2. POST /api/data/upload        → Sube empleados nuevos (con o sin attrition)
3. POST /api/predict            → Obtén predicciones
```

---

## Instalación

```bash
# 1. Clonar y entrar al proyecto
git clone <repo> && cd flask_prediction

# 2. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate

# 3. Instalar dependencias
pip install -e .

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales de Supabase

# 5. Ejecutar
python src/main.py
```

---

## Ejemplo: POST /api/data/upload

```json
{
  "modo": "auto",
  "empleados": [
    {
      "id": "EMP_001",
      "dailyrate": 800,
      "jobsatisfaction": 1,
      "monthlyincome": 2500,
      "yearsatcompany": 2,
      "overtime": 1,
      "attrition": 1
    },
    {
      "id": "EMP_002",
      "dailyrate": 1200,
      "jobsatisfaction": 4,
      "monthlyincome": 5000,
      "yearsatcompany": 8,
      "overtime": 0
    }
  ]
}
```

- `EMP_001` tiene `attrition` → se guarda en Supabase para entrenamiento
- `EMP_002` no tiene `attrition` → se predice con el modelo

---

## Variables de entorno

| Variable | Descripción | Requerida |
|---|---|---|
| `SUPABASE_URL` | URL del proyecto Supabase | ✅ |
| `SUPABASE_KEY` | API Key de Supabase | ✅ |
| `FLASK_DEBUG` | Modo debug (`true`/`false`) | No (default: `false`) |
