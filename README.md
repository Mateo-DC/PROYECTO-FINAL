# ParadigmasLab

Proyecto de aprendizaje en Python que integra teoría de lenguajes, programación funcional, lógica relacional y ciencia de datos en una aplicación FastAPI con HTML estático.

## Inicio rápido

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Luego visita http://127.0.0.1:8000.

## Módulos

1. Lenguajes y programación funcional.
2. Programación lógica con `kanren`.
3. POO con NumPy y pandas.

La documentación completa, los temas cubiertos y los enlaces a cada archivo están en [docs/GUIA_TEMAS.md](docs/GUIA_TEMAS.md).

## Ejecutar con Docker

Requisitos: tener Docker Desktop (Windows/macOS) o Docker Engine y el complemento Docker Compose instalado.

### Iniciar

Desde la carpeta del proyecto:

```bash
docker compose up --build
```

En Windows también puedes ejecutar `run-docker.bat`. En Linux/macOS puedes usar:

```bash
chmod +x run-docker.sh
./run-docker.sh
```

La aplicación estará disponible en:

- Interfaz: http://localhost:8000
- VetData: http://localhost:8000/veterinaria
- API interactiva: http://localhost:8000/docs

### Comandos útiles

```bash
# Ejecutar en segundo plano
docker compose up --build -d

# Ver logs
docker compose logs -f

# Detener y retirar el contenedor
docker compose down

# Reconstruir desde cero (si cambias dependencias)
docker compose build --no-cache
docker compose up
```

VetData mantiene actualmente los datos cargados en memoria del proceso. Al recrear o reiniciar el contenedor, los datos cargados por el usuario se pierden; el dataset de ejemplo se puede volver a cargar desde la interfaz.

## VetData 2.0

[Guía de programación funcional, lógica y POO/ciencia de datos](docs/GUIA_VETERINARIA.md). Incluye pipeline visible, árbol de resolución por streaming y ejemplos de NumPy/pandas. Pruebas: `python -m unittest discover -s tests`.
