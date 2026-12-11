"""Módulo 3: Python multiparadigma, POO, NumPy y pandas."""

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class Learner:
    """Clase base: atributos y comportamiento."""

    name: str
    scores: list[float]

    def average(self) -> float:
        return float(np.mean(self.scores)) if self.scores else 0.0

    def status(self) -> str:
        return "Aprobado" if self.average() >= 11 else "En proceso"


@dataclass
class DataLearner(Learner):
    """Herencia: estudiante con especialidad adicional."""

    specialty: str = "Ciencia de Datos"

    def profile(self) -> dict:
        return {
            "name": self.name,
            "specialty": self.specialty,
            "average": round(self.average(), 2),
            "status": self.status(),
        }


class ClassroomAnalytics:
    """Encapsula la creación y análisis de datos con NumPy y pandas."""

    def __init__(self):
        self.learners = [
            DataLearner("Ana", [16, 18, 17]),
            DataLearner("Luis", [10, 12, 13]),
            DataLearner("Mia", [19, 18, 20]),
            DataLearner("Leo", [8, 9, 11]),
        ]

    def dataframe(self) -> pd.DataFrame:
        rows = [learner.profile() for learner in self.learners]
        return pd.DataFrame(rows)

    def analysis(self) -> dict:
        df = self.dataframe()
        score_matrix = np.array(
            [learner.scores for learner in self.learners], dtype=float
        )
        # Variables, operadores, secuencia, cadenas, condicionales y repetición.
        total_scores = score_matrix.sum(axis=1)
        means = score_matrix.mean(axis=1)
        return {
            "records": df.to_dict(orient="records"),
            "columns": list(df.columns),
            "numpy": {
                "matrix": score_matrix.tolist(),
                "sum_per_learner": total_scores.tolist(),
                "mean_per_learner": np.round(means, 2).tolist(),
                "overall_mean": round(float(score_matrix.mean()), 2),
                "max_score": float(score_matrix.max()),
                "min_score": float(score_matrix.min()),
            },
            "pandas": {
                "descriptive_statistics": df["average"].describe().round(2).to_dict(),
                "approved_count": int((df["status"] == "Aprobado").sum()),
                "group_by_status": df.groupby("status")["name"].count().to_dict(),
            },
            "containers": {
                "array": "NumPy ndarray: matriz numérica de calificaciones.",
                "list": "Lista de objetos Learner.",
                "tuple": "Cada fila de calificaciones puede convertirse en tupla para representar una secuencia inmutable.",
                "dictionary": "profile() produce diccionarios de columnas/valores.",
            },
            "control_flow": "El status usa if/else; la construcción de filas recorre una lista; el cálculo sigue una secuencia de instrucciones.",
            "input_output": "La interfaz web captura texto por formulario; print() se usa en ejecución de consola/servidor para depuración.",
            "modules": "numpy y pandas se importan como módulos; dataclasses simplifica la clase.",
        }
