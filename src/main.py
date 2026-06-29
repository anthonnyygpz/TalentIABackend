"""
main.py
========
Punto de entrada de la aplicación.
Ejecutar con: python src/main.py
"""

from app import create_app
from config.settings import FLASK_DEBUG

app = create_app()

if __name__ == "__main__":
    app.run(debug=FLASK_DEBUG)
