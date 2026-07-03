from typing import Any, Dict, List, Optional, Union
from flask import jsonify


def api_response(
    data: Optional[Union[Dict[str, Any], List[Any]]] = None,
    success: bool = True,
    message: Optional[str] = None,
    error: Optional[str] = None,
    code: int = 200,
):
    """Estructura el payload de respuesta unificado de la API."""
    return (
        jsonify(
            {
                "data": data,
                "success": success,
                "message": message,
                "error": error,
                "code": code,
            }
        ),
        code,
    )
