"""Resolución didáctica de una regla Horn, con unificación real de kanren."""

from kanren import run, var, eq
from .functional import texto

CAMPOS = (
    "mascota",
    "especie",
    "servicio",
    "cliente",
    "importe",
    "fecha",
    "veterinario",
)


def iterar_resolucion(registros, especie="", servicio="", minimo=None):
    """Cada rama intenta resolver la meta atención y luego sus restricciones.
    El generador conserva el estado entre pasos; al fallar vuelve a la meta raíz.
    """
    yield {
        "tipo": "raiz",
        "mensaje": "respuesta(X) :- atención(X), especie(X), servicio(X), importe(X).",
    }
    for indice, fila in enumerate(registros):
        variables = tuple(var() for _ in CAMPOS)
        hecho = tuple(fila[c] for c in CAMPOS)
        solucion = run(1, variables, eq(variables, hecho))
        yield {
            "tipo": "hecho",
            "rama": indice,
            "mensaje": f'Unificar atención({fila["mascota"]}, {fila["especie"]}, {fila["servicio"]}, …)',
            "sustitucion": dict(zip(CAMPOS, solucion[0])) if solucion else {},
        }
        metas = [("Especie", 1, texto(especie)), ("Servicio", 2, texto(servicio))]
        exito = bool(solucion)
        for nombre, pos, valor in metas:
            if not exito:
                break
            if not valor:
                continue
            exito = bool(
                run(1, variables, eq(variables, hecho), eq(variables[pos], valor))
            )
            yield {
                "tipo": "meta",
                "rama": indice,
                "mensaje": f"{nombre}: {hecho[pos]} = {valor}",
                "exito": exito,
            }
        if exito and minimo is not None:
            exito = hecho[4] >= minimo
            yield {
                "tipo": "meta",
                "rama": indice,
                "mensaje": f"Comparación aritmética: {hecho[4]} ≥ {minimo}",
                "exito": exito,
            }
        yield {
            "tipo": "respuesta" if exito else "fallo",
            "rama": indice,
            "mensaje": (
                "Solución encontrada"
                if exito
                else "Falla: retroceso a la siguiente alternativa"
            ),
            **({"respuesta": dict(fila)} if exito else {}),
        }
    yield {"tipo": "fin", "mensaje": "No quedan alternativas."}


def query_records(records, species="", service="", min_amount=None):
    respuestas = [
        p["respuesta"]
        for p in iterar_resolucion(records, species, service, min_amount)
        if p["tipo"] == "respuesta"
    ]
    return {
        "count": len(respuestas),
        "answers": respuestas,
        "explanation": "Resolución de una regla Horn mediante unificación de kanren y comparación aritmética en Python; cada hecho es una alternativa.",
    }


def resumen_logico(registros, especie="", servicio="", minimo=None):
    """Relaciones independientes: selección, proyección y unión por servicio.
    La suma y división son operaciones aritméticas externas a kanren.
    """
    from kanren import Relation, facts, conde

    seleccion = query_records(registros, especie, servicio, minimo)["answers"]
    atencion = Relation()
    if seleccion:
        facts(
            atencion,
            *((i, f["servicio"], f["importe"]) for i, f in enumerate(seleccion)),
        )
    identificador, grupo, monto = var(), var(), var()
    tuplas = (
        run(0, (identificador, grupo, monto), atencion(identificador, grupo, monto))
        if seleccion
        else ()
    )
    grupos = {}
    for nombre in sorted({t[1] for t in tuplas}):
        valores = run(0, (identificador, monto), atencion(identificador, nombre, monto))
        grupos[nombre] = round(sum(v[1] for v in valores), 2)
    total = sum(t[2] for t in tuplas)
    return {
        "cantidad": len(tuplas),
        "total": round(total, 2),
        "promedio": round(total / len(tuplas), 2) if tuplas else 0,
        "por_servicio": grupos,
        "registros": seleccion,
    }
