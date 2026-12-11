"""Pipeline funcional: las etapas reciben datos y devuelven nuevos valores."""

from functools import reduce, partial
from typing import TypeVar, Callable
import unicodedata
import pandas as pd
import math

T = TypeVar("T")
U = TypeVar("U")
ALIASES = {
    "fecha": ("date", "fecha_atencion", "fecha de atención"),
    "mascota": ("pet", "animal", "nombre_mascota"),
    "especie": ("species", "tipo_mascota"),
    "servicio": ("service", "atencion", "consulta"),
    "cliente": ("owner", "propietario", "dueño"),
    "importe": ("amount", "monto", "precio", "total", "ticket"),
    "veterinario": ("vet", "doctor", "medico"),
}


def transformar_lista(valores: list[T], funcion: Callable[[T], U]) -> list[U]:
    """Función genérica de orden superior: recibe una función como parámetro."""
    return list(map(funcion, valores))


def componer(*funciones):
    """Devuelve una función (cierre); reduce encadena las transformaciones."""
    return lambda valor: reduce(
        lambda actual, funcion: funcion(actual), funciones, valor
    )


def clave(valor):
    return "".join(
        c
        for c in unicodedata.normalize("NFKD", str(valor).strip().lower())
        if not unicodedata.combining(c)
    ).replace(" ", "_")


def texto(valor, defecto=""):
    return (
        defecto if pd.isna(valor) else " ".join(str(valor).split()).title() or defecto
    )


def importe(valor):
    try:
        numero = float(str(valor).replace("S/", "").strip().replace(",", "."))
        return round(numero, 2) if math.isfinite(numero) else None
    except (ValueError, TypeError):
        return None


def fecha(valor):
    cadena = str(valor).strip()
    resultado = pd.to_datetime(
        valor, errors="coerce", dayfirst=not (len(cadena) >= 10 and cadena[4:5] == "-")
    )
    return None if pd.isna(resultado) else resultado.strftime("%Y-%m-%d")


def normalizar_fila(fila):
    # partial fija un argumento; lambda aplica funciones a campos específicos.
    opcional = partial(texto, defecto="No indicado")
    return {
        **{
            campo: texto(fila.get(campo))
            for campo in ("mascota", "especie", "servicio")
        },
        "cliente": opcional(fila.get("cliente")),
        "veterinario": opcional(fila.get("veterinario")),
        "fecha": fecha(fila.get("fecha")),
        "importe": importe(fila.get("importe")),
    }


def es_valida(fila):
    return bool(
        fila["fecha"]
        and all(
            map(lambda campo: bool(fila[campo]), ("mascota", "especie", "servicio"))
        )
        and fila["importe"] is not None
        and fila["importe"] >= 0
    )


def eliminar_duplicados(filas):
    # Tuplas inmutables como claves; conserva el orden sin modificar las filas.
    return list({tuple(sorted(fila.items())): fila for fila in filas}.values())


def clean_records(frame):
    equivalencias = {
        clave(alias): campo
        for campo, aliases in ALIASES.items()
        for alias in (campo, *aliases)
    }
    datos = frame.rename(columns=lambda c: equivalencias.get(clave(c), clave(c)))
    if datos.columns.duplicated().any():
        raise ValueError("Columnas equivalentes duplicadas")
    faltantes = set(("fecha", "mascota", "especie", "servicio", "importe")) - set(
        datos.columns
    )
    if faltantes:
        raise ValueError("Faltan columnas: " + ", ".join(sorted(faltantes)))
    originales = datos.to_dict("records")
    normalizadas = transformar_lista(originales, normalizar_fila)
    validas = list(filter(es_valida, normalizadas))
    finales = componer(
        eliminar_duplicados, lambda filas: list(map(lambda f: dict(f), filas))
    )(validas)
    etapas = [
        {"nombre": n, "cantidad": len(f), "ejemplo": f[:2], "codigo": c}
        for n, f, c in [
            ("Entrada", originales, "to_dict"),
            ("Normalización", normalizadas, "map + partial"),
            ("Validación", validas, "filter"),
            ("Sin duplicados", finales, "componer + reduce"),
        ]
    ]
    # La entrada puede contener NaN o fechas Excel; convertir muestras a texto seguro.
    for etapa in etapas:
        etapa["ejemplo"] = [
            {str(k): str(v) for k, v in f.items()} for f in etapa["ejemplo"]
        ]
    return pd.DataFrame(finales, columns=list(ALIASES)), {
        "input_rows": len(originales),
        "valid_rows": len(finales),
        "discarded_rows": len(originales) - len(finales),
        "pipeline": ["renombrar", "map", "filter", "componer", "reduce"],
        "etapas": etapas,
        "total_reduce": round(
            reduce(lambda total, f: total + f["importe"], finales, 0.0), 2
        ),
    }


def format_records(records):
    return transformar_lista(
        records, lambda fila: {**fila, "importe": round(float(fila["importe"]), 2)}
    )


def resumen_funcional(registros, especie="", servicio="", minimo=None):
    """Consulta, transforma y agrega sin modificar la fuente común."""
    from functools import lru_cache

    @lru_cache(maxsize=128)
    def normalizar(valor):
        return texto(valor)

    condiciones = (
        lambda f: not especie or f["especie"] == normalizar(especie),
        lambda f: not servicio or f["servicio"] == normalizar(servicio),
        lambda f: minimo is None or f["importe"] >= minimo,
    )
    seleccion = list(filter(lambda f: all(p(f) for p in condiciones), registros))
    importes = tuple(map(lambda f: f["importe"], seleccion))
    total = reduce(lambda a, b: a + b, importes, 0.0)
    grupos = {
        nombre: round(
            reduce(
                lambda a, f: a + f["importe"],
                filter(lambda f: f["servicio"] == nombre, seleccion),
                0.0,
            ),
            2,
        )
        for nombre in sorted(set(map(lambda f: f["servicio"], seleccion)))
    }
    return {
        "cantidad": len(seleccion),
        "total": round(total, 2),
        "promedio": round(total / len(seleccion), 2) if seleccion else 0,
        "por_servicio": grupos,
        "registros": transformar_lista(seleccion, dict),
    }
