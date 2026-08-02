"""
repositories/employee_repository.py
=====================================
Capa de acceso a datos: Maneja los datos a partir de CSV.
"""

import io
import pandas as pd


class EmployeeRepository:
    """Operaciones de lectura de datos de empleados."""

    def fetch_all(self, content: str) -> list[dict]:
        """
        Devuelve todos los registros de empleados de un CSV.
        """
        file_in_memory = io.StringIO(content)
        df = pd.read_csv(file_in_memory)
        return df.to_dict(orient="records")
