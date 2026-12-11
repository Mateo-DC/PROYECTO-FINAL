"""Módulo 1: lenguajes, paradigmas y programación funcional."""

from functools import reduce
from operator import add
import re
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")


# Programas como funciones; declarativo y sin modificar los datos de entrada.
def normalize_words(text: str) -> tuple[str, ...]:
    """Tokeniza texto en palabras normalizadas (demostración léxica)."""
    return tuple(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", text.lower()))


def word_lengths(words: Iterable[str]) -> tuple[int, ...]:
    return tuple(map(len, words))


def filter_long_words(words: Iterable[str], minimum: int = 5) -> tuple[str, ...]:
    return tuple(filter(lambda word: len(word) >= minimum, words))


def count_words(words: Iterable[str]) -> dict[str, int]:
    # Materializa una sola vez para admitir también iteradores/generadores.
    items = tuple(words)
    return {word: items.count(word) for word in dict.fromkeys(items)}


def compose(*functions: Callable) -> Callable:
    """Función de orden superior: compone funciones de derecha a izquierda."""
    return lambda value: reduce(lambda acc, fn: fn(acc), reversed(functions), value)


def apply_to_all(values: Iterable[T], function: Callable[[T], T]) -> tuple[T, ...]:
    return tuple(map(function, values))


def summarize_text(text: str) -> dict:
    words = normalize_words(text)  # valor inmutable: tupla
    lengths = word_lengths(words)
    total_chars = reduce(add, lengths, 0)
    pipeline = compose(tuple, lambda ws: filter_long_words(ws, 4), normalize_words)
    return {
        "original": text,
        "tokens": list(words),
        "unique_words": len(set(words)),
        "word_count": len(words),
        "long_words": list(filter_long_words(words)),
        "lengths": list(lengths),
        "word_frequency": count_words(words),
        "characters_in_words": total_chars,
        "pipeline_result": list(pipeline(text)),
        "lambda_example": list(apply_to_all(words, lambda word: word.upper())),
    }


LANGUAGE_COMPARISON = [
    {
        "name": "Python",
        "paradigms": "Multiparadigma",
        "typical": "Datos, automatización, web, IA",
    },
    {
        "name": "Java",
        "paradigms": "Orientado a objetos",
        "typical": "Aplicaciones empresariales, Android",
    },
    {
        "name": "JavaScript",
        "paradigms": "Multiparadigma",
        "typical": "Web frontend/backend",
    },
    {"name": "C", "paradigms": "Procedimental", "typical": "Sistemas y bajo nivel"},
    {
        "name": "C++",
        "paradigms": "Multiparadigma",
        "typical": "Sistemas, juegos, alto rendimiento",
    },
    {
        "name": "Haskell",
        "paradigms": "Funcional",
        "typical": "Programación funcional y academia",
    },
    {
        "name": "Prolog",
        "paradigms": "Lógico",
        "typical": "Reglas, inferencia y conocimiento",
    },
]


def language_pipeline(source: str) -> dict:
    """Simulación didáctica de fases; no compila Python real."""
    tokens = re.findall(r"\w+|[()+*/=,-]", source)
    errors = []
    if source.count("(") != source.count(")"):
        errors.append("Error sintáctico: paréntesis sin pareja.")
    if not source.strip():
        errors.append("Error léxico/sintáctico: el código está vacío.")
    return {
        "source": source,
        "phases": [
            {"name": "Código fuente", "detail": source or "(vacío)"},
            {"name": "Análisis léxico", "detail": "Tokens: " + " · ".join(tokens)},
            {
                "name": "Análisis sintáctico",
                "detail": (
                    "Estructura básica revisada."
                    if not errors
                    else "Se detectó un problema."
                ),
            },
            {
                "name": "Análisis semántico",
                "detail": "Se revisan significado, nombres y tipos (simulado).",
            },
            {
                "name": "Traducción",
                "detail": "Compilador: genera código objeto; intérprete: ejecuta instrucciones.",
            },
            {
                "name": "Ejecución",
                "detail": "El programa se ejecutaría en el entorno correspondiente.",
            },
        ],
        "errors": errors,
        "recovery": (
            "Recuperación didáctica: se informa el error y se permite editar el código para volver a analizarlo."
            if errors
            else "Sin errores detectados por esta comprobación simple."
        ),
    }
