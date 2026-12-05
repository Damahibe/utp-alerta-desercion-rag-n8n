# UTP | Automatizaciones y Low-Code
## Entrega de Práctica: Implementación de Arquitectura RAG Sin SQL
### (Orquestación con n8n, Base Vectorial Qdrant y Modelos Locales en Ollama)

---

### Datos del Estudiante y la Entrega
- **Institución:** Universidad Tecnológica de Pereira (UTP)
- **Facultad / Programa:** Ingeniería / Tecnologías de la Información
- **Asignatura:** Automatizaciones y Low-Code
- **Estudiante:** Daniel Hincapié
- **Fecha:** Noviembre 2026
- **Entorno Operativo:** macOS Apple Silicon (M1 Pro) - Docker Compose
- **Stack Tecnológico:** n8n (Low-Code) + Ollama (Llama 3.2 / Nomic) + Qdrant (Vector Store) + PostgreSQL (pgvector)

---

## 1. Evidencias de Ejecución (Capturas de Pantalla)

> [!IMPORTANT]
> A continuación se encuentran los tres espacios designados para anexar las evidencias visuales del correcto funcionamiento de la arquitectura RAG sin SQL.

### Evidencia 1: Topología Completa del Flujo RAG en n8n
*Captura de pantalla de n8n mostrando los dos sub-flujos: (A) Pipeline de Ingesta e Indexación de documentos hacia Qdrant con división recursiva de texto y embeddings Nomic, y (B) Pipeline de Consulta interactiva mediante Chat Trigger, AI Agent, memoria y herramienta vectorial de Qdrant.*

![Flujo RAG en n8n](./capturas/01_rag_flujo_canvas.png)

---

### Evidencia 2: Interfaz de Chat con Respuesta Aumentada por Recuperación
*Captura de la ejecución en vivo del Chat RAG en n8n con todos los nodos validados con chulito verde (AI Agent, Window Buffer Memory, Ollama Llama 3.2, Vector Store Tool, Qdrant Vector Store y Nomic Embeddings), evidenciando el consumo de ~1247 tokens y la aplicación de las directrices de contención de alucinaciones del reglamento UTP.*

![Chat RAG Ejecutado](./capturas/02_rag_chat_ejecutado_clean.png)

---

### Evidencia 3: Puntos Indexados en la Base Vectorial Qdrant
*Captura de la consola o panel web de Qdrant (http://localhost:6333/dashboard) mostrando la colección 'utp_knowledge_base' con estado GREEN, 4 puntos almacenados y configuración de vectores de 768 dimensiones con similitud Coseno.*

![Dashboard de Qdrant](./capturas/03_qdrant_dashboard.png)

---

## 2. Fundamentación Teórica: ¿Qué es RAG Sin SQL?

La arquitectura **RAG (Retrieval-Augmented Generation)** resuelve la principal limitación de los Modelos de Lenguaje Grandes (LLMs): la desactualización de conocimiento y las alucinaciones cuando se les pregunta por información privada o específica de una institución.

```mermaid
flowchart LR
    A["👤 Pregunta del Estudiante\n(Chat Trigger)"] --> B["🧮 Embeddings Ollama\n(nomic-embed-text)"]
    B --> C["🔍 Qdrant Vector Store\n(Búsqueda Similitud Coseno)"]
    C --> D["📄 Fragmentos Recuperados\n(Top-K Chunks del Reglamento)"]
    D --> E["🧠 AI Agent (n8n)\n+ Llama 3.2"]
    A --> E
    E --> F["💬 Respuesta Fundamentada\n(Sin Alucinaciones)"]

    style A fill:#e1f5fe,stroke:#0288d1,stroke-width:2px;
    style B fill:#fff3e0,stroke:#f57c00,stroke-width:2px;
    style C fill:#ede7f6,stroke:#512da8,stroke-width:2px;
    style D fill:#fce4ec,stroke:#c2185b,stroke-width:2px;
    style E fill:#e8f5e9,stroke:#388e3c,stroke-width:2px;
    style F fill:#e0f2f1,stroke:#00796b,stroke-width:2px;
```

A diferencia del enfoque **"RAG con SQL"** (que traduce preguntas a consultas estructuradas `SELECT` sobre bases de datos relacionales), el enfoque **"RAG Sin SQL" o RAG Vectorial** opera sobre lenguaje natural no estructurado mediante similitud semántica:
1. **Representación Semántica:** En lugar de buscar palabras clave exactas (como un buscador tradicional), el texto se transforma en un vector denso (lista de 768 números flotantes generada por `nomic-embed-text`). Frases con diferente redacción pero idéntico significado aterrizan en coordenadas espaciales muy cercanas.
2. **Búsqueda por Distancia:** La base de datos vectorial (**Qdrant**) no evalúa condiciones booleanas `WHERE`, sino que calcula la distancia matemática (**similitud Coseno**) entre el vector de la pregunta del usuario y los vectores de los documentos almacenados, recuperando los *k* fragmentos más pertinentes en milisegundos mediante el algoritmo HNSW.
3. **Generación Fundamentada (Grounding):** El orquestador (**n8n**) toma los fragmentos recuperados y los inyecta dinámicamente en el prompt del LLM (**Llama 3.2**), obligando al modelo a responder exclusivamente a partir de dicha evidencia factual y evitando que invente respuestas.

---

## 3. Explicación Detallada de Cada Bloque del Flujo en n8n

### Pipeline A: Ingesta e Indexación de Conocimiento
- **Trigger Manual (*When clicking 'Test step'*):** Inicia el proceso de carga documental de forma controlada o bajo demanda cuando se incorporan nuevas normativas.
- **Texto de Documento (*Set Node*):** Almacena el texto bruto institucional no estructurado (en este caso, artículos del reglamento estudiantil de la UTP: notas mínimas, cancelación de asignaturas, becas y requisitos de grado).
- **Default Data Loader:** Transforma el flujo de datos sin procesar en objetos estandarizados de tipo `Document` compatibles con el ecosistema LangChain de n8n.
- **Recursive Character Text Splitter:** Divide documentos largos en bloques homogéneos (*chunks* de 400 caracteres con 40 caracteres de solapamiento). El solapamiento evita que oraciones con significado crítico queden truncadas entre bloques consecutivos.
- **Embeddings Ollama (`nomic-embed-text`):** Modelo local de 137M parámetros que convierte cada fragmento textual en un embedding vectorial de 768 dimensiones.
- **Qdrant Ingest Store:** Nodo en modo *insert* que recibe los vectores calculados y los almacena junto con su texto original (*payload*) en la colección `utp_knowledge_base`.

### Pipeline B: Recuperación y Agente de Consulta (Chat RAG)
- **When chat message received (*Chat Trigger*):** Punto de entrada interactivo que captura en tiempo real los mensajes enviados por el estudiante desde la interfaz de chat de n8n.
- **Window Buffer Memory:** Mantiene el hilo conversacional durante los últimos 5 intercambios, permitiendo al usuario hacer preguntas de seguimiento (*"¿Y qué pasa si es en segundo semestre?"*) sin perder el contexto previo.
- **Vector Store Tool (*Qdrant*):** Expone la base de conocimientos vectorial ante el agente como una herramienta (*tool*) invocable cuando la pregunta requiere información factual del reglamento.
- **Qdrant Vector Store + Nomic Embeddings:** Ejecuta la búsqueda semántica recuperando los top-3 fragmentos con mayor similitud respecto a la pregunta del estudiante.
- **Ollama Chat Model (`llama3.2`):** Modelo de 3.2B parámetros que lee la pregunta, analiza los fragmentos entregados por Qdrant y sintetiza una respuesta precisa, formal y respaldada en la normativa.

---

## 4. Infraestructura Local: Docker Compose y Optimización Apple Silicon M1 Pro

Toda la solución se despliega en una arquitectura de microservicios contenerizada sobre una red bridge dedicada llamada `rag-network`:

| Servicio | Contenedor | Puerto | Rol en la Arquitectura |
| :--- | :--- | :--- | :--- |
| **n8n** | `n8n_local` | `5678` | Orquestador visual de flujos y pipelines LangChain |
| **Ollama** | `ollama` | `11434` | Servidor de inferencia local para Llama 3.2 y Nomic Embeddings |
| **Qdrant** | `qdrant` | `6333` | Base de datos vectorial para almacenamiento y búsqueda HNSW |
| **PostgreSQL** | `postgres_rag` | `5432` | Base de datos relacional con extensión pgvector (lista para SQL RAG) |

### Optimización para el Hardware del Estudiante (Apple M1 Pro - 16 GB RAM):
- El binario de Ollama corre dentro de LinuxKit en arquitectura `arm64` nativa de alto rendimiento.
- El consumo combinado de RAM en reposo (n8n + Qdrant + Postgres + Llama 3.2 + Nomic) se sitúa en **~3.1 GB**, operando holgadamente sin inducir swap en el SSD dentro de los 16 GB unificados del Mac.
- La comunicación inter-contenedor opera vía DNS interno de Docker (`http://ollama:11434`, `http://qdrant:6333`), evitando redirecciones erróneas por `localhost`.

---

## 5. Conclusiones y Preparación para el Siguiente Reto (RAG Con SQL)

La implementación de RAG sin SQL demostró que es posible construir un sistema de atención y recuperación institucional 100% privado, con costo cero de licenciamiento por token y con latencias de respuesta óptimas en un solo equipo portátil.

Esta arquitectura sienta las bases directas para la siguiente entrega (**"RAG con SQL"**), en la cual el agente incorporará la base de datos PostgreSQL ya desplegada para responder tanto sobre reglamentos no estructurados (Qdrant) como sobre registros tabulares estructurados (calificaciones y matrículas) mediante Text-to-SQL.

---
*Informe académico elaborado para la entrega del curso Automatizaciones y Low-Code - Universidad Tecnológica de Pereira (UTP).*
