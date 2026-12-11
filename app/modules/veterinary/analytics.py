"""Objetos, herencia y estadística descriptiva con NumPy y pandas."""

import numpy as np
import pandas as pd


class ConjuntoAtenciones:
    """Clase base (objeto de dominio): encapsula y valida los registros de atención."""

    def __init__(self, registros):
        """Constructor: inicializa el objeto validando y cargando los registros."""
        self.set_registros(registros)

    def set_registros(self, registros):
        """Setter explícito: construye el DataFrame y valida que 'importe' sea numérico."""
        self._datos = pd.DataFrame(
            registros,
            columns=[
                "fecha",
                "mascota",
                "especie",
                "servicio",
                "cliente",
                "importe",
                "veterinario",
            ],
        )
        self._datos["importe"] = pd.to_numeric(self._datos["importe"], errors="raise")

    def get_registros(self):
        """Getter explícito: devuelve una copia profunda para proteger el estado interno."""
        return self._datos.copy(deep=True)

    @property
    def registros(self):
        """Propiedad getter: acceso de lectura respaldado por get_registros()."""
        return self.get_registros()

    @registros.setter
    def registros(self, valor):
        """Propiedad setter: escritura validada respaldada por set_registros()."""
        self.set_registros(valor)

    def resumen(self):
        return {"total_attentions": len(self._datos)}


class AnalisisVeterinario(ConjuntoAtenciones):
    """Subclase con herencia de ConjuntoAtenciones: agrega métricas estadísticas."""

    def __init__(self, registros):
        """Constructor de la subclase: delega la inicialización base con super()."""
        super().__init__(registros)

    def agrupar(self, datos, campo):
        return (
            datos.groupby(campo, as_index=False)
            .agg(attentions=("importe", "size"), revenue=("importe", "sum"))
            .to_dict("records")
        )

    def resumen(self):
        datos = self.get_registros()
        importes = datos["importe"].to_numpy(dtype=float)
        medidas = {
            "revenue": np.sum,
            "average_ticket": np.mean,
            "median_ticket": np.median,
            "max_ticket": np.max,
            "min_ticket": np.min,
            "desviacion": np.std,
        }
        datos["mes"] = pd.to_datetime(datos["fecha"]).dt.strftime("%Y-%m")
        return {
            **super().resumen(),
            **{
                nombre: round(float(funcion(importes)), 2) if importes.size else 0
                for nombre, funcion in medidas.items()
            },
            "service_stats": self.agrupar(datos, "servicio"),
            "species_stats": self.agrupar(datos, "especie"),
            "monthly_stats": self.agrupar(datos, "mes"),
            "ejemplo_numpy": importes[:10].tolist(),
            "ejemplo_pandas": datos[["servicio", "importe"]].head(5).to_dict("records"),
        }

    def analyze(self):
        return self.resumen()


VeterinaryAnalytics = AnalisisVeterinario


class ComparacionEstadistica(AnalisisVeterinario):
    """Subclase con herencia de AnalisisVeterinario: filtros y comparativas."""

    def seleccionar(self, especie="", servicio="", minimo=None):
        datos = self.get_registros()
        mascara = np.ones(len(datos), dtype=bool)
        if especie:
            mascara &= datos["especie"].eq(especie.strip().title()).to_numpy()
        if servicio:
            mascara &= datos["servicio"].eq(servicio.strip().title()).to_numpy()
        if minimo is not None:
            mascara &= datos["importe"].ge(minimo).to_numpy()
        return datos.loc[mascara].copy()

    def comparar(self, especie="", servicio="", minimo=None):
        datos = self.seleccionar(especie, servicio, minimo)
        importes = datos["importe"].to_numpy(dtype=float)
        return {
            "cantidad": len(datos),
            "total": round(float(np.sum(importes)), 2),
            "promedio": round(float(np.mean(importes)), 2) if importes.size else 0,
            "por_servicio": datos.groupby("servicio")["importe"]
            .sum()
            .round(2)
            .to_dict(),
            "registros": datos.to_dict("records"),
        }
