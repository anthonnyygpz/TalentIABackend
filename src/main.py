"""
main.py
========
Punto de entrada de la aplicación.
Ejecutar con: python src/main.py
"""

from app import create_app
from config.settings import FLASK_DEBUG
import sys
import subprocess


app = create_app()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        print("Iniciando escuadrones de Gunicorn en producción...")
        subprocess.run(["gunicorn", "--chdir", "src", "-w", "4", "main:app"])
    else:
        print("Iniciando servidor Flask de desarrollo...")
        app.run(debug=FLASK_DEBUG)
