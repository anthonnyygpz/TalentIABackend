# Talent IA Backend - Flask XGBoost Attrition API

API REST diseñada para predecir la probabilidad de abandono laboral de los empleados (attrition) dentro de una organización. Utiliza un modelo de Machine Learning basado en XGBoost que se entrena dinámicamente con datos de recursos humanos almacenados y gestionados a través de **Supabase**.

## 🚀 ¿Qué hace este proyecto?

Este sistema actúa como el cerebro analítico para la retención de talento. Permite:
- **Entrenar modelos predictivos** utilizando el historial de empleados.
- **Predecir el riesgo de fuga** de un empleado actual, devolviendo una probabilidad basada en factores como salario, satisfacción, años en la empresa, horas extras, etc.
- **Carga inteligente de datos:** Un único endpoint para subir información. Si el registro tiene el dato de abandono (`attrition`), se guarda en la base de datos para futuro entrenamiento. Si no lo tiene, se devuelve una predicción del riesgo en tiempo real.

## 🛠️ Tecnologías Principales

- **Python 3.12+**
- **Flask**: Framework web ligero para la API REST.
- **XGBoost & Pandas**: Algoritmo principal para el entrenamiento e inferencia del modelo predictivo y manipulación de datos.
- **Supabase**: Base de datos en la nube (PostgreSQL) para persistencia e historial de empleados.
- **uv**: Gestor de dependencias y paquetes ultrarrápido para Python.

## 📦 Requisitos Previos

1. [Python 3.12](https://www.python.org/downloads/) o superior instalado en tu sistema.
2. [uv](https://github.com/astral-sh/uv) instalado (opcional pero recomendado: `curl -LsSf https://astral.sh/uv/install.sh | sh`).
3. Una cuenta y proyecto en [Supabase](https://supabase.com/) con tu tabla de empleados.

## ⚙️ Instalación

El proyecto recomienda el uso de `uv` para una gestión rápida y segura de dependencias (aunque puedes usar `pip` estándar). Sigue estos pasos:

1. **Clona el repositorio**
   ```bash
   git clone https://github.com/anthonnyygpz/TalentIABackend.git
   cd TalentIABackend
   ```

2. **Crea el entorno virtual e instala dependencias**
   ```bash
   # Usando uv (Recomendado)
   uv venv
   uv pip install -r requirements.txt
   
   # O usando pip tradicional
   python -m venv .venv
   source .venv/bin/activate  # En Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configura las variables de entorno**
   Copia el archivo de ejemplo y agrega tus credenciales reales:
   ```bash
   cp .env.example .env
   ```
   Edita el archivo `.env` asegurándote de colocar tus variables:
   ```env
   SUPABASE_URL=tu_url_de_supabase
   SUPABASE_KEY=tu_api_key_de_supabase
   FLASK_DEBUG=true
   ```

## 🚀 Cómo Ejecutar

Activa tu entorno virtual (si no lo has hecho):
```bash
# En Linux/macOS:
source .venv/bin/activate
# En Windows:
.venv\Scripts\activate
```

Para iniciar el servidor en **modo desarrollo**:
```bash
python src/main.py
```

Para iniciar el servidor en **modo producción** (usando Gunicorn):
```bash
python src/main.py serve
```

## 🔌 Endpoints Principales

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/train` | Entrena el modelo XGBoost con los datos actuales de Supabase y lo guarda localmente. |
| `POST` | `/api/data/upload` | Carga de datos inteligente. Guarda registros con `attrition` en DB o predice si falta este campo. |
| `POST` | `/api/predict` | Recibe datos de empleados en el JSON del body y devuelve la probabilidad de que abandonen la empresa. |
| `GET` | `/api/model/status` | Devuelve información sobre el estado y las métricas (precisión, features) del modelo entrenado. |
| `DELETE` | `/api/model/reset` | Elimina el modelo actual guardado para forzar un reentrenamiento desde cero en la siguiente llamada a `/api/train`. |

### Flujo de uso sugerido:
1. Llamar a `POST /api/train` para generar el modelo inicial.
2. Utilizar `POST /api/data/upload` para enviar información de nuevos empleados o recibir predicciones automáticas de los que aún no tienen un estado de abandono.
3. Alternativamente, consumir `POST /api/predict` directamente desde un frontend o sistema de RRHH.

## 🏗️ Arquitectura del Proyecto

El código está estructurado bajo principios de Clean Architecture para asegurar escalabilidad y separación de responsabilidades:

- **`src/app/routes/`**: Controladores que manejan peticiones HTTP (Capa de Presentación).
- **`src/services/`**: Lógica central de negocio (entrenamiento, carga, predicciones).
- **`src/repositories/`**: Abstracción y acceso exclusivo a Supabase (Capa de Datos).
- **`src/config/`**: Gestión centralizada de variables de entorno y constantes estáticas.
- **`models/`**: Directorio donde se guarda dinámicamente el modelo `xgb_model.json` tras el entrenamiento (no subido al repositorio).
