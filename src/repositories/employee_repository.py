"""
repositories/employee_repository.py
=====================================
Capa de acceso a datos: ÚNICA clase que habla con Supabase.
Ningún servicio ni route debe importar supabase directamente.
"""

from supabase import Client, create_client

from config.settings import SUPABASE_URL, SUPABASE_KEY, EMPLOYEES_TABLE


def _client() -> Client:
    """Crea un cliente Supabase bajo demanda (sin estado global)."""
    return create_client(SUPABASE_URL, SUPABASE_KEY)


class EmployeeRepository:
    """Operaciones CRUD sobre la tabla de empleados en Supabase."""

    def fetch_all(self) -> list[dict]:
        """
        Devuelve todos los registros de la tabla de empleados.
        Raises una excepción si falla la conexión.
        """
        response = _client().table(EMPLOYEES_TABLE).select("*").execute()
        return response.data or []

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
