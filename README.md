# Sistema Local de Alerta Temprana de Deserción Universitaria & RAG (UTP)

**Asignatura:** Automatizaciones y Low-Code  
**Institución:** Universidad Tecnológica de Pereira (UTP) — Facultad de Ingeniería  
**Estudiante:** Daniel Hincapié  

Entorno local 100% reproducible en **Docker Compose** que integra **Machine Learning explicable (XGBoost + SHAP)**, **LLMs locales (Ollama)**, **bases de datos vectoriales y relacionales (Qdrant + PostgreSQL/pgvector)** y **automatización Low-Code (n8n)** para la predicción temprana de la deserción universitaria y generación automática de planes de intervención.

---

## Arquitectura del Sistema

Todos los contenedores se comunican internamente mediante DNS sobre la red Docker `rag-network` (sin depender de APIs externas pagas):

```mermaid
flowchart LR
    A["Webhook / Prueba Manual (n8n)"] --> B["API ML FastAPI (XGBoost + SHAP)"]
    B --> C{"¿Riesgo ALTO o MEDIO?"}
    C -- "Sí (>= 35%)" --> D["Ollama Local (Llama 3.2) -> Plan de Intervención"]
    D --> E["PostgreSQL (pgvector) -> Tabla alertas_desercion"]
    C -- "No (< 35%)" --> F["PostgreSQL -> Registro Bajo Riesgo"]
    E --> G["Respuesta JSON / Alerta a Bienestar"]
    F --> G
```

### Servicios incluidos en `docker-compose.yml`

| Servicio | Contenedor | Imagen | Puerto Local | Host Interno (n8n) | Función |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `n8n` | `n8n_local` | `docker.n8n.io/n8nio/n8n:latest` | `5678` | `http://n8n:5678` | Orquestador de flujos Low-Code y webhooks |
| `ollama` | `ollama` | `ollama/ollama:latest` | `11434` | `http://ollama:11434` | Inferencia local (`llama3.2` y `nomic-embed-text`) |
| `qdrant` | `qdrant` | `qdrant/qdrant:latest` | `6333` | `http://qdrant:6333` | Base de datos vectorial (RAG documental) |
| `postgres` | `postgres_rag` | `pgvector/pgvector:pg16` | `5432` | `postgres:5432` | Base de datos relacional + `pgvector` (SQL RAG y alertas) |
| `ml-desercion` | `ml_desercion_api` | Build local (`./ml-desercion`) | `8000` | `http://ml-desercion:8000` | Microservicio FastAPI con XGBoost + TreeSHAP |

---

## Requisitos Previos (Qué descargar e instalar)

1. **[Docker Desktop](https://www.docker.com/products/docker-desktop/)** (Windows 10/11 con WSL2, macOS o Linux).
   - **Memoria recomendada en Docker Desktop:** mínimo **8 GB de RAM** (*Settings -> Resources*).
   - **Espacio libre en disco:** ~6–8 GB (imágenes Docker + modelos de Ollama).
2. **[Git](https://git-scm.com/downloads)** para clonar el repositorio.
3. *(Opcional)* **Python 3** si deseas ejecutar el script `seed_qdrant.py` desde el host.

> **Nota para equipos con GPU NVIDIA (Windows/Linux):** Si tienes GPU NVIDIA configurada con NVIDIA Container Toolkit, puedes añadir el bloque `deploy.resources.reservations.devices` al servicio `ollama` en `docker-compose.yml`. En **macOS (Apple Silicon)** o equipos sin GPU dedicada, funciona directamente tal como está configurado.

---

## Instalación y Despliegue Rápido (Paso a Paso)

### 1. Clonar el repositorio
```bash
git clone https://github.com/Damahibe/utp-alerta-desercion-rag-n8n.git
cd utp-alerta-desercion-rag-n8n
```

### 2. Opción A — Despliegue automático (macOS / Linux / Git Bash)
```bash
chmod +x setup.sh
./setup.sh
```
Este script levanta los 5 contenedores, entrena automáticamente el modelo ML + SHAP con el dataset UCI (`ml-desercion/data/data.csv`), descarga `llama3.2` y `nomic-embed-text` en Ollama e inicializa las tablas en PostgreSQL y Qdrant.

### 2. Opción B — Despliegue manual (Windows PowerShell / cualquier SO)

1. **Levantar el stack y construir el microservicio ML:**
   ```bash
   docker compose up -d --build
   docker compose ps
   ```
   *(En el primer arranque, `ml_desercion_api` entrena automáticamente Regresión Logística, Random Forest y XGBoost sobre los 4.424 registros de UCI y genera el modelo y las gráficas en `ml-desercion/artifacts/`.)*

2. **Descargar los modelos recomendados en Ollama:**
   ```bash
   docker exec -it ollama ollama pull llama3.2
   docker exec -it ollama ollama pull nomic-embed-text
   docker exec -it ollama ollama list
   ```

3. **Inicializar las tablas en PostgreSQL (`rag_database`):**
   ```bash
   docker exec -i postgres_rag psql -U utp_admin -d rag_database < seeds/seed_utp_postgres.sql
   docker exec -i postgres_rag psql -U utp_admin -d rag_database < ml-desercion/init_alertas_table.sql
   ```

4. *(Opcional)* **Poblar la colección vectorial en Qdrant para el flujo RAG sin SQL:**
   ```bash
   python3 seeds/seed_qdrant.py
   ```

---

## Configuración de Workflows en n8n

1. Abre **n8n** en http://localhost:5678 y crea tu cuenta local inicial.
2. Configura las credenciales locales en n8n (*Credentials -> Add Credential*) usando los **hosts internos de Docker** (nunca `localhost`):
   - **PostgreSQL (`Postgres UTP Database`):**
     - Host: `postgres` | Puerto: `5432` | Database: `rag_database`
     - User: `utp_admin` | Password: `utp_secret_password` | SSL: `disable`
   - **Ollama (`Ollama account`):** Base URL: `http://ollama:11434`
   - **Qdrant (`Qdrant Local Service`):** URL: `http://qdrant:6333`
3. Importa los workflows JSON de la carpeta `workflows/` (*Import from File*):
   - **`workflows/workflow_alerta_desercion_ml.json`** — Alerta temprana de deserción (Webhook/Manual -> ML+SHAP -> IF -> Ollama Llama 3.2 -> PostgreSQL).
   - **`workflows/workflow_rag_sin_sql.json`** — Chatbot RAG vectorial con Qdrant + `nomic-embed-text` + `llama3.2`.
   - **`workflows/workflow_rag_con_sql.json`** — Agente Text-to-SQL + PGVector sobre PostgreSQL.
4. Asocia las credenciales creadas a los nodos correspondientes y **activa/publica** el workflow `workflow_alerta_desercion_ml.json`.

---

## Pruebas Rápidas de Verificación

### Probar la API ML + SHAP directamente
- Documentación interactiva Swagger: **http://localhost:8000/docs**
- Verificar salud y métricas:
  ```bash
  curl http://localhost:8000/health
  curl http://localhost:8000/metrics
  ```

### Probar el flujo completo *end-to-end* en n8n
**Caso 1 — Estudiante de Bajo Riesgo (respuesta en <1 s):**
```bash
curl -s -X POST http://localhost:5678/webhook/alerta-desercion \
  -H "Content-Type: application/json" \
  -d '{
    "codigo_estudiantil": "UTP-2026-0019",
    "nombre_completo": "Alejandro Restrepo Gil",
    "carrera": "Ingeniería de Sistemas y Computación",
    "features": {
      "Tuition fees up to date": 1,
      "Debtor": 0,
      "Scholarship holder": 1,
      "Age at enrollment": 19,
      "Curricular units 1st sem (approved)": 6,
      "Curricular units 2nd sem (approved)": 6
    }
  }'
```

**Caso 2 — Estudiante de Alto Riesgo (dispara alerta + plan de intervención con Ollama Llama 3.2):**
```bash
curl -s -X POST http://localhost:5678/webhook/alerta-desercion \
  -H "Content-Type: application/json" \
  -d '{
    "codigo_estudiantil": "UTP-2026-0142",
    "nombre_completo": "Camila Gómez Torres",
    "carrera": "Ingeniería de Sistemas y Computación",
    "features": {
      "Tuition fees up to date": 0,
      "Debtor": 1,
      "Scholarship holder": 0,
      "Age at enrollment": 27,
      "Curricular units 1st sem (enrolled)": 6,
      "Curricular units 1st sem (approved)": 1,
      "Curricular units 2nd sem (enrolled)": 6,
      "Curricular units 2nd sem (approved)": 0
    }
  }'
```

### Verificar alertas guardadas en PostgreSQL
```bash
docker exec -it postgres_rag psql -U utp_admin -d rag_database \
  -c "SELECT id, codigo_estudiantil, nombre_completo, clase_predicha, probabilidad_desercion, nivel_riesgo FROM alertas_desercion ORDER BY id;"
```

---

## Resultados del Modelo de Machine Learning (Dataset UCI)

Dataset oficial: *Predict Students' Dropout and Academic Success* (UCI ML Repository ID 697, DOI `10.24432/C5MC89` — **4.424 estudiantes, 36 variables, 0 valores nulos**).

| Modelo | Recall (`Dropout`) | Precision (`Dropout`) | F1-Macro | ROC-AUC Macro | ROC-AUC (`Dropout`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **XGBoost (Producción)** | **0.7148** | 0.8120 | **0.7041** | **0.8883** | **0.9154** |
| Random Forest | 0.7113 | 0.8211 | 0.7031 | 0.8882 | 0.9117 |
| Regresión Logística | 0.6831 | 0.8472 | 0.6927 | 0.8767 | 0.9093 |

### Gráficas Generadas

| Comparación de Modelos | Matriz de Confusión (XGBoost) |
| :---: | :---: |
| ![Comparación de Modelos](ml-desercion/artifacts/model_comparison.png) | ![Matriz de Confusión](ml-desercion/artifacts/confusion_matrix_dropout.png) |

![Importancia Global SHAP](ml-desercion/artifacts/shap_feature_importance.png)

---

## Estructura del Repositorio

```text
.
├── docker-compose.yml                        # Orquestación de los 5 contenedores en rag-network
├── setup.sh                                  # Script de despliegue rápido en un comando
├── README.md                                 # Guía completa de instalación, uso y resultados
├── .gitignore                                # Exclusión de archivos temporales y binarios regenerables
├── workflows/
│   ├── workflow_alerta_desercion_ml.json     # Flujo principal: Alerta Temprana ML + SHAP + Ollama + SQL
│   ├── workflow_rag_sin_sql.json             # Flujo RAG vectorial con Qdrant
│   └── workflow_rag_con_sql.json             # Flujo RAG con SQL + PGVector
├── seeds/
│   ├── seed_utp_postgres.sql                 # Esquema académico y datos iniciales PostgreSQL
│   └── seed_qdrant.py                        # Carga de embeddings de reglamento UTP en Qdrant
└── ml-desercion/
    ├── Dockerfile                            # Imagen Python 3.11-slim para el servicio ML
    ├── requirements.txt                      # FastAPI, scikit-learn, XGBoost, SHAP, Matplotlib
    ├── train_model.py                        # Entrenamiento, comparación y gráficas SHAP
    ├── app.py                                # API REST (/health, /metrics, /sample-students, /predict)
    ├── init_alertas_table.sql                # DDL de la tabla alertas_desercion
    ├── data/data.csv                         # Dataset oficial UCI (4.424 registros)
    └── artifacts/                            # Métricas JSON y gráficas PNG generadas
```

---

## Apagar el Entorno

Para liberar RAM y batería al finalizar:
```bash
docker compose stop
```
*(Tus datos, flujos de n8n y modelos descargados permanecen guardados en los volúmenes persistentes de Docker.)*
