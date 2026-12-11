"""Demostración opcional de consola: input(), print(), secuencia y control.

La aplicación principal es web; este archivo demuestra la entrada por teclado
tradicional que se sustituye por formularios HTML en FastAPI.
"""

import numpy as np


def classify_score(score: float) -> str:
    if score >= 11:
        return "Aprobado"
    return "En proceso"


def main() -> None:
    name = input("Nombre del estudiante: ")  # entrada por teclado
    raw_scores = input("Notas separadas por coma (ej. 14,16,18): ")
    scores = [float(value.strip()) for value in raw_scores.split(",") if value.strip()]
    score_tuple = tuple(scores)  # tupla inmutable
    score_array = np.array(score_tuple)  # arreglo NumPy
    average = float(score_array.mean()) if len(score_array) else 0.0
    profile = {"name": name, "average": round(average, 2)}  # diccionario

    print("\n--- Resumen ---")  # salida por pantalla
    print(f"Estudiante: {profile['name']}")
    print(f"Notas: {list(score_tuple)}")
    print(f"Promedio: {profile['average']}")
    print(f"Estado: {classify_score(average)}")

    # Instrucción repetitiva y arreglo/lista.
    for index, score in enumerate(score_array, start=1):
        print(f"Nota {index}: {score}")


if __name__ == "__main__":
    main()
