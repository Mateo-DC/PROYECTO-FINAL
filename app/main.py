"""Aplicación FastAPI: API didáctica y entrega HTML estático."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from app.modules.paradigms import summarize_text, language_pipeline, LANGUAGE_COMPARISON
from app.modules.logic import query_logic
from app.modules.data_science import ClassroomAnalytics

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="ParadigmasLab", description="Laboratorio visual de paradigmas y ciencia de datos")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.mount("/guide", StaticFiles(directory=BASE_DIR.parent / "docs"), name="guide")
app.mount("/source", StaticFiles(directory=BASE_DIR), name="source")
app.mount("/project", StaticFiles(directory=BASE_DIR.parent), name="project")

class TextRequest(BaseModel):
    text: str = "La programación funcional transforma listas mediante funciones puras y valores inmutables."

class CodeRequest(BaseModel):
    source: str = "resultado = (2 + 3)"

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/api/overview")
def overview():
    return {"title": "ParadigmasLab", "modules": [
        {"id": "languages", "title": "Lenguajes y funcional", "description": "Paradigmas, traducción y pipeline funcional."},
        {"id": "logic", "title": "Programación lógica", "description": "Hechos, reglas, unificación y consultas relacionales."},
        {"id": "data", "title": "POO y ciencia de datos", "description": "Clases, herencia, NumPy y pandas."},
    ]}

@app.post("/api/functional")
def functional(request: TextRequest):
    return summarize_text(request.text)

@app.post("/api/translation")
def translation(request: CodeRequest):
    return language_pipeline(request.source)

@app.get("/api/languages")
def languages():
    return LANGUAGE_COMPARISON

@app.get("/api/logic")
def logic():
    return query_logic()

@app.get("/api/data")
def data():
    return ClassroomAnalytics().analysis()

# Demo de caso real: módulos funcional, lógico y ciencia de datos en una subcarpeta.
from fastapi import UploadFile, File, HTTPException, Query
from app.modules.veterinary.orchestrator import VeterinaryDemo

veterinary_demo = VeterinaryDemo()

@app.get("/veterinaria", include_in_schema=False)
def veterinary_page():
    return FileResponse(BASE_DIR / "static" / "veterinary.html")

@app.post("/api/veterinary/sample")
def veterinary_sample():
    return veterinary_demo.load_sample()

@app.post("/api/veterinary/upload")
async def veterinary_upload(file: UploadFile = File(...)):
    try:
        content = await file.read()
        return veterinary_demo.load_bytes(file.filename or "data.csv", content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/api/veterinary/records")
def veterinary_records():
    return veterinary_demo.snapshot()

@app.get("/api/veterinary/query")
def veterinary_query(species: str = "", service: str = "", min_amount: float | None = None):
    return veterinary_demo.query(species, service, min_amount)

@app.get("/api/veterinary/analytics")
def veterinary_analytics():
    return veterinary_demo.analytics()

@app.get('/api/veterinary/trace')
def veterinary_trace(species: str = '', service: str = '', min_amount: float | None = None):
    import json
    from fastapi.responses import StreamingResponse
    from app.modules.veterinary.logic_queries import iterar_resolucion
    registros = list(veterinary_demo.records)
    return StreamingResponse((json.dumps(p, ensure_ascii=False)+'\n' for p in iterar_resolucion(registros,species,service,min_amount)), media_type='application/x-ndjson')

@app.get('/api/veterinary/compare')
def veterinary_compare(species: str = '', service: str = '', min_amount: float | None = None):
    return veterinary_demo.comparar(species, service, min_amount)
