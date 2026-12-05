# UNIVERSIDAD TECNOLÓGICA DE PEREIRA (UTP)
## FACULTAD DE INGENIERÍA
### Asignatura: Automatizaciones y Low-Code
**Informe Académico y Técnico de Entrega de Práctica: RAG con SQL (Text-to-SQL & PGVector)**

---

### Metadatos del Proyecto
- **Estudiante:** Daniel Hincapié
- **Fecha:** Noviembre 2026
- **Entorno Operativo:** macOS Apple Silicon (M1 Pro) - Docker Compose
- **Stack Tecnológico:** n8n (Low-Code) + Ollama (Llama 3.2 / Nomic) + PostgreSQL (pgvector:pg16)
- **ID de Flujo en n8n:** `jciwMryT3CmizVAA` (`UTP - RAG con SQL (PostgreSQL + Text-to-SQL + Llama 3.2)`)

---

## 1. Evidencias de Ejecución (Capturas de Pantalla)

### Evidencia 1: Topología del Flujo RAG con SQL en n8n
> *Lienzo interactivo de n8n mostrando el flujo completo con disparador de chat, el agente AI Agent (SQL & Analytics), Ollama Chat Model (Llama 3.2), Window Buffer Memory, la herramienta Postgres Tool conectada a `rag_database`, y la rama paralela de ingesta PGVector.*

![Topología RAG con SQL en n8n](capturas/01_rag_sql_flujo_canvas.png)

---

### Evidencia 2: Ejecución Interactiva en Chat de n8n (Text-to-SQL en Vivo)
> *Ventana de chat de n8n evidenciando la consulta formulada en lenguaje natural, la traducción automática a SQL SELECT ejecutada en PostgreSQL y la respuesta sintetizada de forma estructurada para el usuario.*

![Chat de n8n con Text-to-SQL](capturas/02_rag_sql_chat_ejecutado.png)

---

### Evidencia 3: Consola PostgreSQL y Verificación de Tablas Relacionales
> *Terminal interactiva dentro del contenedor `postgres_rag` (`psql`) confirmando la existencia de las tablas (`estudiantes`, `carreras`, `matriculas`, `asignaturas`, `documentos_institucionales`) y la extensión `vector`.*

![Terminal de psql con Tablas UTP](capturas/03_postgres_psql_tablas.png)

---

## 2. Resumen Ejecutivo y Justificación de RAG con SQL

En el desarrollo de asistentes empresariales basados en Inteligencia Artificial Generativa, la arquitectura RAG tradicional basada en similitud vectorial (RAG sin SQL) presenta limitaciones estructurales críticas cuando se enfrenta a fuentes de datos relacionales y preguntas que requieren precisión cuantitativa.

La búsqueda semántica mediante embeddings es idónea para recuperar párrafos no estructurados (normativas, manuales, correos), pero es **incapaz de responder con exactitud** a preguntas como:
- *"¿Cuántos estudiantes tienen promedio superior a 4.0?"*
- *"¿Cuál es el promedio acumulado general por carrera?"*
- *"¿Qué asignaturas tuvieron mayor tasa de reprobación en 2024-1?"*

En estos casos, los modelos de lenguaje intentan estimar respuestas probabilísticas, incurriendo frecuentemente en **alucinaciones numéricas**.

La arquitectura **RAG con SQL (Text-to-SQL)** aborda este desafío convirtiendo las preguntas en lenguaje natural en consultas SQL sintácticamente válidas y ejecutándolas de manera determinística sobre un motor relacional (**PostgreSQL**). Posteriormente, el modelo de lenguaje (**Llama 3.2**) recibe el conjunto de resultados exactos (JSON) y sintetiza una respuesta explicativa, clara y cordial para el usuario.

---

## 3. Arquitectura Técnica del Entorno Desplegado

La solución fue desplegada sobre macOS Apple Silicon (M1 Pro con 16 GB de memoria unificada) mediante Docker Compose, aislando los servicios en una red puente bridge de alto rendimiento (`rag-network`):

```mermaid
flowchart TD
    User([Usuario / Estudiante]) -->|Pregunta en Lenguaje Natural| Chat[Chat Trigger en n8n]
    Chat --> Agent[AI Agent - SQL & Analytics]
    
    subgraph Core_Agent [Agente Inteligente n8n]
        Agent <-->|Historial Conversacional| Mem[Window Buffer Memory]
        Agent <-->|Razonamiento y Text-to-SQL| Ollama[Ollama LLM - Llama 3.2]
        Agent -->|Invoca con query SELECT| Tool[Postgres Tool]
    end
    
    subgraph Data_Layer [Capa de Datos Docker]
        Tool -->|Ejecuta SQL en tiempo real| Postgres[(PostgreSQL 16 + pgvector)]
        Postgres -->|Devuelve filas JSON exactas| Tool
    end
    
    Tool --> Agent
    Agent -->|Respuesta sintetizada y explicada| User
```

### Componentes del Stack:
1. **n8n (`n8nio/n8n`):** Orquestador de flujos Low-Code expuesto en el puerto `5678`. Gestiona la lógica conversacional, el enrutamiento de herramientas (Tools) y la memoria del agente.
2. **Ollama (`ollama/ollama`):** Servidor local de inferencia expuesto en el puerto `11434`. Aloja el modelo generativo **Llama 3.2** (3B parámetros) optimizado para Apple Silicon y el modelo de embeddings **Nomic Embed Text** (768 dimensiones).
3. **PostgreSQL con PGVector (`pgvector/pgvector:pg16`):** Motor relacional robusto expuesto en el puerto `5432` con la extensión `pgvector` habilitada, permitiendo tanto consultas transaccionales/analíticas de tablas SQL como operaciones vectoriales nativas.
4. **Qdrant (`qdrant/qdrant`):** Base de datos vectorial utilizada en la práctica anterior para RAG no estructurado, coexistiendo en la misma red Docker.

---

## 4. Modelado y Población de la Base de Datos Relacional (UTP)

Para contextualizar la práctica en la Universidad Tecnológica de Pereira, se implementó un modelo entidad-relación que representa la gestión académica institucional:

- **`carreras`:** Catálogo de programas de pregrado y posgrado con su respectiva facultad, duración en semestres y costo base de matrícula.
- **`estudiantes`:** Registro de estudiantes con identificación, carrera matriculada, semestre actual, promedio acumulado ponderado, estado académico (`'Activo'`, `'Prueba Académica'`), estado de beca (`'Beca Excelencia'`, `'Beca Deportiva'`, etc.) y ciudad de origen.
- **`asignaturas`:** Materias ofertadas por la universidad con su código institucional, créditos académicos y departamento docente.
- **`matriculas`:** Historial de calificaciones por estudiante y asignatura para cada periodo académico (`'2024-1'`), incluyendo nota definitiva (0.0 a 5.0) y estado de aprobación.
- **`documentos_institucionales`:** Tabla con soporte de vectores de 768 dimensiones (tipo `VECTOR`) para documentos normativos de la UTP, permitiendo búsquedas semánticas híbridas.

### Script SQL DDL y DML Ejecutado
```sql
-- Inicialización de Esquema UTP en PostgreSQL
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE carreras (
    id SERIAL PRIMARY KEY,
    codigo_carrera VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    facultad VARCHAR(100) NOT NULL,
    duracion_semestres INT DEFAULT 10,
    costo_base NUMERIC(10,2) DEFAULT 1200000.00
);

CREATE TABLE estudiantes (
    id SERIAL PRIMARY KEY,
    codigo_estudiantil VARCHAR(20) UNIQUE NOT NULL,
    nombre_completo VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    carrera_id INT NOT NULL REFERENCES carreras(id),
    semestre_actual INT NOT NULL,
    promedio_acumulado NUMERIC(3,2) NOT NULL,
    estado_academico VARCHAR(30) NOT NULL DEFAULT 'Activo',
    tiene_beca BOOLEAN NOT NULL DEFAULT FALSE,
    tipo_beca VARCHAR(50) DEFAULT 'Ninguna',
    ciudad_origen VARCHAR(80) NOT NULL,
    fecha_ingreso DATE NOT NULL
);

CREATE TABLE asignaturas (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    creditos INT NOT NULL,
    departamento VARCHAR(100) NOT NULL
);

CREATE TABLE matriculas (
    id SERIAL PRIMARY KEY,
    estudiante_id INT NOT NULL REFERENCES estudiantes(id),
    asignatura_id INT NOT NULL REFERENCES asignaturas(id),
    periodo VARCHAR(10) NOT NULL,
    nota_definitiva NUMERIC(3,2) NOT NULL,
    estado_materia VARCHAR(20) NOT NULL
);
```

---

## 5. Configuración e Implementación en n8n

La integración se estructuró a través del flujo **`UTP - RAG con SQL (PostgreSQL + Text-to-SQL + Llama 3.2)`** (`Workflow ID: jciwMryT3CmizVAA`):

1. **Credencial PostgreSQL:** Se creó la credencial de tipo `postgres` apuntando al host interno de Docker `postgres` en el puerto `5432`, base de datos `rag_database` y usuario `utp_admin`.
2. **AI Agent:** Configurado en modo ReAct con un context window de 5 mensajes en memoria (`Window Buffer Memory`) para mantener el hilo de la conversación.
3. **Ollama Chat Model:** Conectado a `http://ollama:11434` con temperatura `0.2` para maximizar la precisión sintáctica del código SQL y minimizar variaciones.
4. **Postgres Tool:** Nodo dinámico `n8n-nodes-base.postgresTool` configurado con la operación `executeQuery`. Utiliza la expresión:
   ```javascript
   ={{ $fromAI('query', 'The SELECT SQL query to execute in PostgreSQL database') }}
   ```
   permitiendo al agente suministrar la sentencia SQL generada en tiempo real.
5. **Rama PGVector:** Incluye una rama paralela con `Postgres PGVector Store`, `Embeddings Ollama (Nomic)` y `Recursive Character Text Splitter` para demostrar la capacidad de PGVector de albergar embeddings institucionales.

---

## 6. Casos de Uso Validados (Pregunta -> SQL -> Resultado)

### Caso 1: Ranking de Excelencia Académica y Asignación de Becas
- **Pregunta:** *"¿Cuáles son los estudiantes con mejor promedio de la universidad, qué carrera estudian y tienen beca?"*
- **SQL Generado por Llama 3.2:**
  ```sql
  SELECT e.nombre_completo, c.nombre AS carrera, e.promedio_acumulado, e.tiene_beca, e.tipo_beca 
  FROM estudiantes e 
  JOIN carreras c ON e.carrera_id = c.id 
  ORDER BY e.promedio_acumulado DESC LIMIT 5;
  ```
- **Resultado Obtenido de PostgreSQL:**
  1. Alejandro Restrepo | Ingeniería de Sistemas y Computación | Promedio: 4.80 | Beca Excelencia
  2. Laura Henao | Medicina | Promedio: 4.75 | Beca Excelencia
  3. Daniel Hincapié | Ingeniería de Sistemas y Computación | Promedio: 4.65 | Beca Excelencia
  4. Valentina Morales | Ingeniería de Sistemas y Computación | Promedio: 4.45 | Beca Excelencia
  5. Sofía Ospina | Ingeniería Industrial | Promedio: 4.30 | Beca Deportiva

### Caso 2: Detección Temprana de Riesgo Académico (Prueba Académica)
- **Pregunta:** *"¿Qué estudiantes se encuentran en estado de Prueba Académica y cuál es su promedio?"*
- **SQL Generado por Llama 3.2:**
  ```sql
  SELECT e.codigo_estudiantil, e.nombre_completo, c.nombre AS carrera, e.promedio_acumulado 
  FROM estudiantes e 
  JOIN carreras c ON e.carrera_id = c.id 
  WHERE e.estado_academico = 'Prueba Académica';
  ```
- **Resultado Obtenido de PostgreSQL:**
  - Camila Gómez (Cód. 108804) | Ingeniería de Sistemas | Promedio: 2.85 | Estado: Prueba Académica
  - Santiago Vargas (Cód. 108810) | Ingeniería Mecánica | Promedio: 2.70 | Estado: Prueba Académica

### Caso 3: Agregación Analítica de Rendimiento por Programa
- **Pregunta:** *"¿Cuál es el promedio acumulado general y el total de estudiantes en Ingeniería de Sistemas?"*
- **SQL Generado por Llama 3.2:**
  ```sql
  SELECT COUNT(*) AS total_estudiantes, ROUND(AVG(e.promedio_acumulado), 2) AS promedio_general 
  FROM estudiantes e 
  JOIN carreras c ON e.carrera_id = c.id 
  WHERE c.nombre ILIKE '%Sistemas%';
  ```
- **Resultado Obtenido:** Total estudiantes = 5 | Promedio ponderado carrera = 4.11 / 5.0.

### Caso 4: Análisis de Asignaturas con Mayor Reprobación
- **Pregunta:** *"¿Cuáles asignaturas tienen estudiantes reprobados en el periodo 2024-1?"*
- **SQL Generado por Llama 3.2:**
  ```sql
  SELECT a.nombre AS asignatura, COUNT(*) AS total_reprobados 
  FROM matriculas m 
  JOIN asignaturas a ON m.asignatura_id = a.id 
  WHERE m.estado_materia = 'Reprobada' AND m.periodo = '2024-1' 
  GROUP BY a.nombre 
  ORDER BY total_reprobados DESC;
  ```
- **Resultado Obtenido:** Cálculo Diferencial (CB101) con 2 reprobados; Álgebra Lineal (CB202) con 1 reprobado.

---

## 7. Matriz Comparativa: RAG Sin SQL vs. RAG Con SQL

| Dimensión de Análisis | RAG Sin SQL (Vectorial - Qdrant) | RAG Con SQL (Relacional - PostgreSQL) |
| :--- | :--- | :--- |
| **Tipo de Datos** | No estructurados (PDFs, normativas, documentos de texto) | Altamente estructurados (tablas relacionales normalizadas) |
| **Mecanismo de Búsqueda** | Similitud semántica coseno sobre vectores densos | Álgebra relacional determinística (SELECT, WHERE, JOIN) |
| **Capacidad de Agregación** | Nula (no puede calcular promedios ni sumas exactas) | Nativa (COUNT, AVG, SUM, MAX, MIN, GROUP BY, HAVING) |
| **Riesgo de Alucinación** | Moderado a alto en datos numéricos | Cero en datos (la consulta devuelve la verdad de la base) |
| **Requisito del LLM** | Comprensión de lectura y síntesis contextual | Comprensión de esquemas DDL y traducción Text-to-SQL |
| **Motor de Almacenamiento** | Base vectorial dedicada (Qdrant) | Motor relacional (PostgreSQL) o híbrido (PGVector) |
| **Caso de Uso Principal** | Consultas sobre reglamentos, estatutos y políticas | Analítica de notas, promedios, becas y estadísticas |

---

## 8. Conclusiones Técnicas y Recomendaciones

1. **Viabilidad de Modelos Locales Pequeños:** El modelo local Llama 3.2 (3B) demostró una alta competencia en la generación de consultas SQL PostgreSQL válidas cuando se le proporciona un System Message debidamente enriquecido con los nombres de tablas, columnas y tipos de datos (Schema Grounding).
2. **Factualidad Determinística:** RAG con SQL elimina la causa principal de alucinaciones en chatbots institucionales cuando se consultan datos numéricos. Mientras que el RAG vectorial adivina o interpola valores, el motor SQL computa el resultado real de manera exacta.
3. **Seguridad y Privilegios Mínimos:** La implementación de herramientas de consulta SQL requiere medidas estrictas de ciberseguridad: el usuario de base de datos (`utp_admin`) debe poseer permisos de sólo lectura (`SELECT`) en tablas de producción, y las sentencias generadas deben ser validadas para mitigar riesgos de inyección SQL destructiva.
4. **Hacia un Enfoque Híbrido:** La presencia de la extensión `pgvector` en PostgreSQL abre la puerta al **RAG Híbrido**: una única infraestructura donde se pueden almacenar simultáneamente tablas transaccionales y colecciones de vectores, simplificando la arquitectura DevOps institucional.
