"""
app/routes/template.py
==========================
GET /api/template

Devuelve el template de un con los campos de la tabla de empleados.
"""

from flask import Blueprint, jsonify, make_response
import io
import pandas as pd
from config.settings import FEATURE_COLUMNS


bp = Blueprint("template", __name__)


@bp.get("/template")
def template():
    """Devuelve el template de un con los campos de la tabla de empleados."""

    try:
        df = pd.DataFrame(columns=FEATURE_COLUMNS)
        df.insert(0, "id", None)
        output = io.StringIO()
        df.to_csv(output, index=False, encoding="utf-8")

        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = "attachment; filename=template.csv"
        response.headers["Content-Type"] = "text/csv; charset=utf-8"

        return response
    except Exception as exc:
        return jsonify({"error": f"Error inesperado: {exc}"}), 500
