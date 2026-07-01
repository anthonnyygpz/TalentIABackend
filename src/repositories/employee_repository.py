"""
repositories/employee_repository.py
=====================================
Capa de acceso a datos: ÚNICA clase que habla con Supabase.
Ningún servicio ni route debe importar supabase directamente.
"""

import io

from supabase import Client, create_client

from config.settings import SUPABASE_URL, SUPABASE_KEY, EMPLOYEES_TABLE
from typing_extensions import deprecated
import pandas as pd


def _client() -> Client:
    """Crea un cliente Supabase bajo demanda (sin estado global)."""
    return create_client(SUPABASE_URL, SUPABASE_KEY)


class EmployeeRepository:
    """Operaciones CRUD sobre la tabla de empleados en Supabase."""

    @deprecated("Usa 'nueva_funcion' en su lugar")
    def fetch_all_db(self) -> list[dict]:
        """
        Devuelve todos los registros de la tabla de empleados.
        Raises una excepción si falla la conexión.
        """
        response = _client().table(EMPLOYEES_TABLE).select("*").execute()
        return response.data or []

    def fetch_all(self, content: str) -> list[dict]:
        """
        Devuelve todos los registros de empleados de un CSV.
        """
        file_in_memory = io.StringIO(content)
        df = pd.read_csv(file_in_memory)
        return df.to_dict(orient="records")

    def insert_many(self, records: list[dict]) -> tuple[int, list[str]]:
        """
        Inserta múltiples registros en la tabla de empleados.

        Returns:
            (cantidad_guardada, lista_de_errores)
        """
        client = _client()
        saved = 0
        errors: list[str] = []

        for record in records:
            record_id = record.get("id", "?")
            try:
                client.table(EMPLOYEES_TABLE).insert(record).execute()
                saved += 1
            except Exception as exc:
                errors.append(f"Error en registro '{record_id}': {exc}")

        return saved, errors
