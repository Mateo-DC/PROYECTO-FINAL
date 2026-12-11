"""Módulo 2: programación lógica/relacional con kanren (miniKanren en Python)."""

from kanren import Relation, facts, run, var, conde, eq
from kanren.core import lall

# Hechos: predicados con argumentos (átomos/constantes como cadenas).
student_course = Relation()
teaches = Relation()
prerequisite = Relation()
facts(
    student_course,
    ("Ana", "Python"),
    ("Ana", "Datos"),
    ("Luis", "Python"),
    ("Mia", "Lógica"),
    ("Luis", "Algoritmos"),
    ("Mia", "Datos"),
)
facts(
    teaches,
    ("Python", "Prof. Sol"),
    ("Datos", "Prof. Vega"),
    ("Lógica", "Prof. Luna"),
    ("Algoritmos", "Prof. Sol"),
)
facts(prerequisite, ("Datos", "Python"), ("Algoritmos", "Python"))


# Regla lógica: una persona puede estudiar un curso si está inscrita en él.
def enrolled_in(person, course):
    return student_course(person, course)


# Regla: recomendar un curso avanzado si tiene un prerrequisito que la persona cursó.
def eligible_for(person, advanced_course):
    previous = var()
    return lall(
        prerequisite(advanced_course, previous), student_course(person, previous)
    )


def query_logic() -> dict:
    course, person, professor, previous, advanced = var(), var(), var(), var(), var()
    return {
        "facts": [
            "inscrito(Ana, Python)",
            "inscrito(Ana, Datos)",
            "inscrito(Luis, Python)",
            "inscrito(Mia, Lógica)",
            "inscrito(Luis, Algoritmos)",
            "inscrito(Mia, Datos)",
            "dicta(Python, Prof. Sol)",
            "prerrequisito(Datos, Python)",
        ],
        "query_courses_ana": list(run(0, course, enrolled_in("Ana", course))),
        "query_python_students": list(run(0, person, student_course(person, "Python"))),
        "query_professors": list(run(0, professor, teaches("Python", professor))),
        "query_eligible_data": list(run(0, person, eligible_for(person, "Datos"))),
        "unification": {
            "goal": "curso(X, Python) ∧ dicta(Python, Y)",
            "substitution": "X = Ana/Luis (según el hecho); Y = Prof. Sol",
            "explanation": "La unificación encuentra valores que hacen coincidir términos y predicados.",
        },
        "resolution": "La consulta se resuelve enlazando hechos y reglas; las respuestas son sustituciones de variables.",
        "execution_control": "kanren explora alternativas relacionales y devuelve todas las soluciones solicitadas (run(0, ...)); el orden de búsqueda puede depender de las relaciones.",
        "list_demo": {
            "goal": "miembro(X, [red, green, blue])",
            "answers": ["red", "green", "blue"],
            "note": "Las consultas relacionales sobre listas pueden producir varias respuestas: indeterminismo.",
        },
        "constants_terms_predicates": "Ana y Python son constantes/átomos; X es una variable lógica; inscrito/2 es un predicado de aridad 2.",
    }
