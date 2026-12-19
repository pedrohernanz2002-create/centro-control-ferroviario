# Centro de control ferroviario con IA agéntica

Prototipo de centro de control para la red ferroviaria española. Lee en directo la posición y el retraso de los trenes de larga distancia, detecta retrasos anómalos e incidencias que afectan a varios servicios, y responde en lenguaje natural citando protocolos y documentos. Además, registra y muestra métricas de su propio funcionamiento.

Proyecto de evaluación continua de la asignatura *Programación Avanzada y Entornos de Desarrollo para la IA*.

## Qué hace

- **Panel de estado de la red** (Streamlit): número de trenes y de anómalos, calidad del dato, alertas de retrasos graves, incidencias que afectan a varios servicios, tabla de trenes con retraso anómalo y mapa de trenes y estaciones coloreado por gravedad.
- **Detección**: un retraso es anómalo si supera el límite estadístico Q3 + 1,5 × IQR de los retrasos del momento. La gravedad (leve, media o grave) sigue los umbrales del protocolo: 30 y 60 minutos. Una incidencia que afecta a varios servicios son dos o más trenes anómalos con los mismos dos extremos, en cualquier sentido.
- **Agente** con 5 herramientas de solo lectura, con un modelo local (Ollama, `llama3.2:3b`) que elige la herramienta. Las respuestas que se pueden calcular las genera el código. Las preguntas de «qué hacer ante N minutos» las resuelve una regla en código, que devuelve los apartados del protocolo de su nivel.
- **RAG** sobre 4 documentos (ChromaDB y `bge-m3`). Las fuentes las añade el código desde los metadatos, así que cada respuesta cita de dónde sale.
- **Guardrails**:
  - De entrada: inyección de instrucciones, datos personales, peticiones ajenas y ámbito, todo comprobado antes de llamar al modelo.
  - De salida: las cifras de la respuesta tienen que salir de los datos.
- **Monitorización**: cada pregunta se registra en un log JSON Lines (`logs/agente.jsonl`). Un panel muestra el número de peticiones, el porcentaje de bloqueadas, los errores, la latencia, las llamadas al modelo, los tokens, los motivos de bloqueo y las herramientas usadas.

## Requisitos

- Windows, macOS o Linux con **Python 3.12** (64 bits).
- [Ollama](https://ollama.com) instalado y en marcha, con los modelos `llama3.2:3b` (unos 2 GB) y `bge-m3` (unos 1,2 GB).
- Conexión a internet para la API de RadarDeTrenes.
- No hace falta ninguna clave ni cuenta: el modelo corre en local y la API es pública.

## Instalación

Comandos para PowerShell en Windows. En macOS o Linux, el entorno se activa con `source .venv/bin/activate`.

```powershell
git clone https://github.com/pedrohernanz2002-create/centro-control-ferroviario.git
cd centro-control-ferroviario
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull llama3.2:3b
ollama pull bge-m3
python src/indexar_docs.py
```

El último comando crea la base vectorial en `chroma_db/` a partir de `docs/`. Hay que ejecutarlo una vez, porque esa carpeta no está en Git. Debe terminar con `Fragmentos guardados: 25`.

## Configuración (opcional)

Los valores configurables están en `src/configuracion.py`: modelos, dirección de Ollama, rutas, API y caché. Para cambiar alguno, copia `.env.example` como `.env` y edítalo. El archivo `.env` no se sube a Git. Si no existe, se usan los valores por defecto. Por defecto, el modelo se ejecuta solo en la CPU (`NUM_GPU=0`).

## Uso

```powershell
python -m streamlit run src/app.py --server.headless true
```

Después, abre `http://localhost:8501`. Algunas preguntas de ejemplo para el chat:

- ¿Qué trenes van con retraso?
- ¿Hay algún corredor con varios trenes retrasados?
- ¿Qué debo hacer si un tren lleva 40 minutos de retraso?
- ¿Qué derechos tiene un viajero si su tren lleva 60 minutos de retraso?

Para guardar una captura de la flota en `data/raw/` (el histórico), ejecuta `python src/ver_flota.py`.

## Pruebas y evaluación

```powershell
python -m pytest -q
python evaluacion/evaluar_agente.py
```

- **pytest**: 83 pruebas de todo lo que se calcula con código. Cubren la gravedad con sus valores límite, el límite IQR, los corredores, los guardrails, la regla de los minutos, el protocolo por nivel, las métricas, la configuración y las estaciones. No necesitan Ollama ni conexión.
- **Evaluación del agente**: 21 casos con Ollama y datos en directo. Hay peticiones que debe rechazar, consultas de trenes y corredores, niveles, seis redacciones de la pregunta de protocolo y dos casos de control. Comprueba la herramienta elegida, quién la eligió (regla o modelo), los textos esperados y las fuentes. El informe se guarda en `outputs/`, junto con su log `logs/evaluacion.jsonl`. Tarda unos 2-3 minutos en CPU. Los casos de trenes y corredores dependen de los datos del momento.

## Estructura

```
src/          código de la aplicación
  app.py, panel_metricas.py          interfaz de Streamlit y panel de métricas
  agente.py, herramientas.py         agente y sus 5 herramientas
  reglas.py, guardrails.py           regla de los minutos y guardrails
  protocolo.py, responder_rag.py     protocolo por nivel y RAG
  indexar_docs.py                    creación de la base vectorial
  analisis.py                        límite IQR, gravedad y corredores
  datos_trenes.py, estaciones.py     datos en directo y estaciones
  monitorizacion.py, metricas.py     log, contador de tokens y métricas
  configuracion.py                   configuración (.env opcional)
  ver_flota.py, explorar_estaciones.py   capturas y limpieza del CSV de estaciones
tests/        pruebas de pytest
evaluacion/   evaluación del agente
docs/         documentos de la base de conocimiento
data/raw/     datos originales (las capturas de la flota no se suben a Git)
data/processed/  estaciones limpias
apuntes/      scripts de exploración y aprendizaje (no forman parte de la aplicación)
```

## Datos, documentos y atribución

- **Datos en directo**: API pública de [RadarDeTrenes](https://radardetrenes.com/docs) (`/api/v1/fleet?type=ld`), con datos de **Renfe y ADIF**. Atribución: Renfe, ADIF y RadarDeTrenes. La API admite 10 peticiones por minuto, y la aplicación guarda la descarga en caché durante 60 segundos.
- **Estaciones**: listado de estaciones de [Renfe Data](https://data.renfe.com), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es). El original está en `data/raw/estaciones.csv` y la versión limpia en `data/processed/estaciones_limpio.csv`.
- **Base de conocimiento** (`docs/`):
  - Dos **resúmenes de documentos reales y públicos**: las [condiciones generales de Renfe Viajeros](https://www.renfe.com/es/es/ayuda/informacion-legal-viajeros/condiciones-generales/condiciones-generales-renfe-viajeros.html) y los [derechos de los pasajeros de tren en la UE](https://europa.eu/youreurope/citizens/travel/passenger-rights/rail/index_es.htm). Se consultaron el 12/12/2026; las cifras pueden cambiar, así que hay que contrastarlas con la fuente.
  - Dos **protocolos ficticios**, escritos con fines docentes para este prototipo: retraso grande e incidencia que afecta a varios servicios. **No son procedimientos reales de Renfe ni de Adif.**

## Limitaciones principales

- Es un prototipo local: un modelo de 3B en CPU, sin autenticación y sin despliegue.
- La consulta en lenguaje natural no entiende cualquier redacción. La regla reconoce las formas habituales de preguntar qué hacer, y el resto depende del modelo.
- No usa ninguna fuente de incidencias de infraestructura. Las incidencias se deducen de los retrasos.
- Con muy pocos trenes en circulación (de madrugada), el límite IQR sube mucho y puede no marcar como anómalo un retraso grave. Las alertas del panel sí lo muestran, porque usan el umbral fijo de 60 minutos.
- No hay contenedores ni CI/CD: eran opcionales.
