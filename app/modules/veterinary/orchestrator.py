"""Controlador/orquestador de la demo veterinaria: carga, limpia, consulta y analiza."""

from io import BytesIO, StringIO
import pandas as pd
from .functional import clean_records, format_records
from .logic_queries import query_records
from .analytics import VeterinaryAnalytics

SAMPLE = pd.DataFrame(
    [
        {
            "Fecha": "2026-01-05",
            "Mascota": "Luna",
            "Especie": "Perro",
            "Servicio": "Consulta general",
            "Cliente": "María Rojas",
            "Importe": 80,
            "Veterinario": "Dr. Salazar",
        },
        {
            "Fecha": "2026-01-06",
            "Mascota": "Michi",
            "Especie": "Gato",
            "Servicio": "Vacunación",
            "Cliente": "Carlos Vega",
            "Importe": 120,
            "Veterinario": "Dra. Paredes",
        },
        {
            "Fecha": "2026-01-08",
            "Mascota": "Rocky",
            "Especie": "Perro",
            "Servicio": "Consulta general",
            "Cliente": "Ana Torres",
            "Importe": 65,
            "Veterinario": "Dr. Salazar",
        },
        {
            "Fecha": "2026-02-02",
            "Mascota": "Nala",
            "Especie": "Gato",
            "Servicio": "Laboratorio",
            "Cliente": "José Díaz",
            "Importe": 210,
            "Veterinario": "Dra. Paredes",
        },
        {
            "Fecha": "2026-02-12",
            "Mascota": "Luna",
            "Especie": "Perro",
            "Servicio": "Desparasitación",
            "Cliente": "María Rojas",
            "Importe": 45,
            "Veterinario": "Dr. Salazar",
        },
        {
            "Fecha": "2026-02-18",
            "Mascota": "Toby",
            "Especie": "Perro",
            "Servicio": "Vacunación",
            "Cliente": "Luis León",
            "Importe": 110,
            "Veterinario": "Dra. Paredes",
        },
        {
            "Fecha": "2026-03-03",
            "Mascota": "Michi",
            "Especie": "Gato",
            "Servicio": "Consulta general",
            "Cliente": "Carlos Vega",
            "Importe": 75,
            "Veterinario": "Dr. Salazar",
        },
        {
            "Fecha": "2026-03-14",
            "Mascota": "Kira",
            "Especie": "Ave",
            "Servicio": "Consulta general",
            "Cliente": "Eva Cruz",
            "Importe": 90,
            "Veterinario": "Dr. Salazar",
        },
    ]
)


class VeterinaryDemo:
    """Orquesta módulos especializados; mantiene dataset en memoria para la demo local."""

    def __init__(self):
        self.records: list[dict] = []
        self.cleaning: dict = {}

    def load_frame(self, frame: pd.DataFrame) -> dict:
        cleaned, report = clean_records(frame)
        self.records = format_records(cleaned.to_dict(orient="records"))
        self.cleaning = report
        return self.snapshot()

    def load_bytes(self, filename: str, content: bytes) -> dict:
        name = filename.lower()
        if name.endswith(".csv"):
            try:
                frame = pd.read_csv(BytesIO(content), encoding="utf-8-sig")
            except UnicodeDecodeError:
                frame = pd.read_csv(BytesIO(content), encoding="latin-1")
        elif name.endswith((".xlsx",)):
            frame = pd.read_excel(BytesIO(content))
        else:
            raise ValueError(
                "Formato no compatible. Carga un archivo CSV o Excel (.xlsx)."
            )
        return self.load_frame(frame)

    def load_sample(self) -> dict:
        return self.load_frame(SAMPLE.copy())

    def snapshot(self) -> dict:
        return {
            "count": len(self.records),
            "records": self.records,
            "cleaning": self.cleaning,
        }

    def query(
        self, species: str = "", service: str = "", min_amount: float | None = None
    ) -> dict:
        return query_records(self.records, species, service, min_amount)

    def analytics(self) -> dict:
        return VeterinaryAnalytics(self.records).analyze()

    def comparar(self, especie="", servicio="", minimo=None):
        """Cada paradigma recibe una copia de la misma fuente, no la salida de otro."""
        from copy import deepcopy
        from .functional import resumen_funcional
        from .logic_queries import resumen_logico
        from .analytics import ComparacionEstadistica

        fuente = deepcopy(self.records)
        argumentos = (especie, servicio, minimo)
        return {
            "funcional": resumen_funcional(deepcopy(fuente), *argumentos),
            "logico": resumen_logico(deepcopy(fuente), *argumentos),
            "datos": ComparacionEstadistica(deepcopy(fuente)).comparar(*argumentos),
        }
