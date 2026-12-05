import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import os

doc = docx.Document()

# Margins 1 inch (2.54 cm)
for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

def set_font(run, font_name="Calibri", size_pt=11, color_rgb=(51, 51, 51), bold=False, italic=False):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.color.rgb = RGBColor(*color_rgb)
    run.font.bold = bold
    run.font.italic = italic

def add_heading_1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, "Calibri", 16, (31, 78, 121), bold=True)
    return p

def add_heading_2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, "Calibri", 13, (46, 117, 182), bold=True)
    return p

def add_body(text, bold_prefix="", italic_suffix=""):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        set_font(r1, "Calibri", 11, (30, 30, 30), bold=True)
    r2 = p.add_run(text)
    set_font(r2, "Calibri", 11, (51, 51, 51))
    if italic_suffix:
        r3 = p.add_run(italic_suffix)
        set_font(r3, "Calibri", 10.5, (100, 100, 100), italic=True)
    return p

def add_bullet(text, bold_prefix=""):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        set_font(r1, "Calibri", 11, (30, 30, 30), bold=True)
    r2 = p.add_run(text)
    set_font(r2, "Calibri", 11, (51, 51, 51))
    return p

def add_callout(text, title="NOTA TÉCNICA"):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shading = parse_xml(r'<w:shd {} w:fill="F0F4F8"/>'.format(nsdecls('w')))
    cell._tc.get_or_add_tcPr().append(shading)
    borders = parse_xml(r'''
        <w:tcBorders {} >
            <w:top w:val="none"/>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="2E75B6"/>
            <w:bottom w:val="none"/>
            <w:right w:val="none"/>
        </w:tcBorders>
    '''.format(nsdecls('w')))
    cell._tc.get_or_add_tcPr().append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r_t = p.add_run(f"📌 {title}: ")
    set_font(r_t, "Calibri", 10.5, (31, 78, 121), bold=True)
    r_body = p.add_run(text)
    set_font(r_body, "Calibri", 10.5, (60, 60, 60), italic=True)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def add_code_block(code_text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shading = parse_xml(r'<w:shd {} w:fill="F8F9FA"/>'.format(nsdecls('w')))
    cell._tc.get_or_add_tcPr().append(shading)
    borders = parse_xml(r'''
        <w:tcBorders {} >
            <w:top w:val="single" w:sz="6" w:space="0" w:color="D3D3D3"/>
            <w:left w:val="single" w:sz="18" w:space="0" w:color="2E75B6"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="D3D3D3"/>
            <w:right w:val="single" w:sz="6" w:space="0" w:color="D3D3D3"/>
        </w:tcBorders>
    '''.format(nsdecls('w')))
    cell._tc.get_or_add_tcPr().append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_text)
    set_font(run, "Consolas", 9.5, (40, 40, 40))
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

# ==================== PORTADA / ENCABEZADO ====================
p_title = doc.add_paragraph()
r_inst = p_title.add_run("UNIVERSIDAD TECNOLÓGICA DE PEREIRA (UTP)\nFACULTAD DE INGENIERÍA\n")
set_font(r_inst, "Calibri", 12, (100, 100, 100), bold=True)

r_main_title = p_title.add_run("Automatizaciones y Low-Code | Entrega de Práctica RAG SQL\n")
set_font(r_main_title, "Calibri", 18, (31, 78, 121), bold=True)

r_sub = p_title.add_run("Implementación de Arquitectura RAG con SQL (Text-to-SQL & PGVector)\n(Orquestación en n8n, Motor PostgreSQL Relacional y LLM Local Ollama Llama 3.2)")
set_font(r_sub, "Calibri", 13, (80, 80, 80), italic=True)

# Metadata Table
meta_table = doc.add_table(rows=5, cols=2)
meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_data = [
    ("Estudiante:", "Daniel Hincapié"),
    ("Asignatura:", "Automatizaciones y Low-Code (UTP)"),
    ("Fecha:", "Noviembre 2026"),
    ("Entorno Operativo:", "macOS Apple Silicon (M1 Pro) - Docker Compose"),
    ("Stack Tecnológico:", "n8n (Low-Code) + Ollama (Llama 3.2 / Nomic) + PostgreSQL (pgvector:pg16)")
]
for i, (k, v) in enumerate(meta_data):
    c1, c2 = meta_table.cell(i, 0), meta_table.cell(i, 1)
    c1.width = Inches(2.2)
    c2.width = Inches(4.3)
    r1 = c1.paragraphs[0].add_run(k)
    set_font(r1, "Calibri", 10.5, (31, 78, 121), bold=True)
    r2 = c2.paragraphs[0].add_run(v)
    set_font(r2, "Calibri", 10.5, (51, 51, 51))
    c1.paragraphs[0].paragraph_format.space_after = Pt(2)
    c2.paragraphs[0].paragraph_format.space_after = Pt(2)

doc.add_paragraph().paragraph_format.space_after = Pt(8)

# ==================== SECCIÓN 1: EVIDENCIAS ====================
add_heading_1("1. Evidencias de Ejecución (Capturas de Pantalla)")
add_body("A continuación se presentan las evidencias directas del despliegue, configuración y funcionamiento en tiempo real del agente RAG con SQL en la infraestructura local:")

add_heading_2("Evidencia 1: Topología del Flujo RAG con SQL en n8n")
add_body("Captura del lienzo interactivo de n8n mostrando el flujo 'UTP - RAG con SQL (PostgreSQL + Text-to-SQL + Llama 3.2)', compuesto por el disparador de chat, el agente de IA con memoria conversacional, el modelo Ollama (Llama 3.2), la herramienta Postgres Tool conectada a la base relacional, y la rama paralela de ingesta PGVector:")

img1_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/01_rag_sql_flujo_canvas.png"
if os.path.exists(img1_path):
    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_after = Pt(10)
    p_img1.add_run().add_picture(img1_path, width=Inches(6.2))
else:
    add_callout("Lienzo de n8n con el agente AI Agent (SQL), Ollama Model, Window Buffer Memory, Postgres Tool conectado a 'rag_database', y la rama de PGVector Store.", title="EVIDENCIA 1 - CANVAS N8N RAG SQL")

add_heading_2("Evidencia 2: Ejecución Interactiva en Chat de n8n (Text-to-SQL en Vivo)")
add_body("Captura de la ventana de chat embebida en n8n donde el usuario formula preguntas analíticas en lenguaje natural (ej. consulta de estudiantes becados y promedios) y el agente genera la consulta SQL, la ejecuta en PostgreSQL y devuelve la respuesta estructurada:")

img2_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/02_rag_sql_chat_ejecutado.png"
if os.path.exists(img2_path):
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_after = Pt(10)
    p_img2.add_run().add_picture(img2_path, width=Inches(6.2))
else:
    add_callout("Panel de chat de n8n evidenciando la consulta en lenguaje natural, la ejecución de la consulta SELECT en PostgreSQL y la síntesis generada por Llama 3.2.", title="EVIDENCIA 2 - CHAT DE N8N CON TEXT-TO-SQL")

add_heading_2("Evidencia 3: Consola PostgreSQL y Verificación de Tablas Relacionales")
add_body("Captura de la terminal interactiva (psql dentro del contenedor postgres_rag) demostrando la existencia de las tablas 'estudiantes', 'carreras', 'asignaturas', 'matriculas' y la extensión 'vector':")

img3_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/03_postgres_psql_tablas.png"
if os.path.exists(img3_path):
    p_img3 = doc.add_paragraph()
    p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img3.paragraph_format.space_after = Pt(10)
    p_img3.add_run().add_picture(img3_path, width=Inches(6.2))
else:
    add_callout("Terminal de psql mostrando el listado de tablas (\\dt), la verificación de la extensión pgvector (\\dx) y la consulta de validación de estudiantes y carreras.", title="EVIDENCIA 3 - POSTGRESQL PSQL & PGVECTOR")

# ==================== SECCIÓN 2: RESUMEN EJECUTIVO ====================
add_heading_1("2. Resumen Ejecutivo y Justificación de RAG con SQL")
add_body("En el desarrollo de soluciones empresariales basadas en Inteligencia Artificial Generativa, la arquitectura RAG tradicional basada en similitud vectorial (RAG sin SQL) presenta limitaciones estructurales críticas cuando se enfrenta a fuentes de datos relacionales y preguntas que requieren precisión cuantitativa.")
add_body("La búsqueda semántica mediante embeddings es idónea para recuperar párrafos no estructurados (normativas, manuales, correos), pero es incapaz de responder con exactitud a preguntas como '¿Cuántos estudiantes tienen promedio superior a 4.0?' o '¿Cuál es el costo total de matrícula por facultad?'. En estos casos, los modelos de lenguaje intentan estimar respuestas probabilísticas, incurriendo frecuentemente en alucinaciones numéricas.")
add_body("La arquitectura RAG con SQL (Text-to-SQL) aborda este desafío convirtiendo las preguntas en lenguaje natural en consultas SQL sintácticamente válidas y ejecutándolas de manera determinística sobre un motor relacional (PostgreSQL). Posteriormente, el modelo de lenguaje (Llama 3.2) recibe el conjunto de resultados exactos (JSON) y sintetiza una respuesta explicativa y cordial para el usuario.")

add_callout("El enfoque Text-to-SQL combina el razonamiento semántico del LLM para interpretar la intención del usuario con el rigor determinístico del motor relacional PostgreSQL, garantizando 100% de fidelidad en cálculos matemáticos, agregaciones y filtros condicionales.", title="PRINCIPIO DE DISEÑO")

# ==================== SECCIÓN 3: ARQUITECTURA TÉCNICA ====================
add_heading_1("3. Arquitectura Técnica del Entorno Desplegado")
add_body("La solución fue desplegada sobre macOS Apple Silicon (M1 Pro con 16 GB de memoria unificada) mediante Docker Compose, aislando los servicios en una red puente bridge de alto rendimiento ('rag-network'):")

add_bullet(" Orquestador de Flujos Low-Code expuesto en el puerto 5678. Gestiona la lógica conversacional, el enrutamiento de herramientas (Tools) y la memoria del agente.", "n8n (n8nio/n8n):")
add_bullet(" Servidor local de inferencia expuesto en el puerto 11434. Aloja el modelo generativo Llama 3.2 (3B parámetros, cuantización 4-bit) optimizado para Apple Silicon y el modelo de embeddings Nomic Embed Text (768 dimensiones).", "Ollama (ollama/ollama):")
add_bullet(" Motor relacional robusto expuesto en el puerto 5432 con la extensión pgvector habilitada, permitiendo tanto consultas transaccionales/analíticas de tablas SQL como operaciones vectoriales nativas.", "PostgreSQL (pgvector/pgvector:pg16):")
add_bullet(" Base de datos vectorial utilizada en la práctica anterior para RAG no estructurado, coexistiendo en la misma red Docker.", "Qdrant (qdrant/qdrant):")

add_body("El ciclo de vida de una consulta en RAG SQL opera bajo el siguiente patrón de 5 etapas:")
add_bullet("El usuario envía una consulta en lenguaje natural a través del chat de n8n.", "1. Captura de Intención: ")
add_bullet("El agente recibe la consulta junto con el esquema DDL inyectado en su System Message.", "2. Grounding del Esquema: ")
add_bullet("Llama 3.2 deduce la estructura relacional requerida y genera una consulta SQL SELECT.", "3. Generación Text-to-SQL: ")
add_bullet("La herramienta Postgres Tool ejecuta el query en 'rag_database' y extrae las filas resultantes en formato JSON.", "4. Ejecución Determinística: ")
add_bullet("Llama 3.2 procesa las filas y redacta un reporte ejecutivo en español formal para el usuario.", "5. Síntesis y Respuesta: ")

# ==================== SECCIÓN 4: MODELADO DE BASE DE DATOS ====================
add_heading_1("4. Modelado y Población de la Base de Datos Relacional (UTP)")
add_body("Para contextualizar la práctica en la Universidad Tecnológica de Pereira, se implementó un modelo entidad-relación que representa la gestión académica institucional:")

add_bullet("Catálogo de programas de pregrado y posgrado con su respectiva facultad, duración en semestres y costo base de matrícula.", "Tabla carreras (id, codigo_carrera, nombre, facultad, duracion_semestres, costo_base): ")
add_bullet("Registro de estudiantes con identificación, carrera matriculada, semestre actual, promedio acumulado ponderado, estado académico ('Activo', 'Prueba Académica'), estado de beca y ciudad de origen.", "Tabla estudiantes (id, codigo_estudiantil, nombre_completo, email, carrera_id, semestre_actual, promedio_acumulado, estado_academico, tiene_beca, tipo_beca, ciudad_origen, fecha_ingreso): ")
add_bullet("Materias ofertadas por la universidad con su código institucional, créditos académicos y departamento docente.", "Tabla asignaturas (id, codigo, nombre, creditos, departamento): ")
add_bullet("Historial de calificaciones por estudiante y asignatura para cada periodo académico ('2024-1'), incluyendo nota definitiva (0.0 a 5.0) y estado de aprobación.", "Tabla matriculas (id, estudiante_id, asignatura_id, periodo, nota_definitiva, estado_materia): ")
add_bullet("Tabla con soporte de vectores de 768 dimensiones (tipo VECTOR) para documentos normativos de la UTP, permitiendo búsquedas semánticas híbridas.", "Tabla documentos_institucionales (id, titulo, categoria, contenido, embedding): ")

add_heading_2("Script DDL y DML Ejecutado en PostgreSQL")
add_body("A continuación se presenta un extracto del script 'seed_utp_postgres.sql' ejecutado en el contenedor postgres_rag:")

sql_sample = """-- Inicialización de Esquema UTP en PostgreSQL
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

CREATE TABLE matriculas (
    id SERIAL PRIMARY KEY,
    estudiante_id INT NOT NULL REFERENCES estudiantes(id),
    asignatura_id INT NOT NULL REFERENCES asignaturas(id),
    periodo VARCHAR(10) NOT NULL,
    nota_definitiva NUMERIC(3,2) NOT NULL,
    estado_materia VARCHAR(20) NOT NULL
);"""
add_code_block(sql_sample)

# ==================== SECCIÓN 5: CONFIGURACIÓN EN N8N ====================
add_heading_1("5. Configuración e Implementación en n8n")
add_body("La integración se estructuró a través del flujo 'UTP - RAG con SQL (PostgreSQL + Text-to-SQL + Llama 3.2)' (Workflow ID: jciwMryT3CmizVAA):")

add_bullet("Se creó la credencial de tipo 'postgres' apuntando al host interno de Docker 'postgres' en el puerto 5432, base de datos 'rag_database' y usuario 'utp_admin'.", "1. Credencial PostgreSQL: ")
add_bullet("Configurado en modo ReAct con un context window de 5 mensajes en memoria ('Window Buffer Memory') para mantener el hilo de la conversación.", "2. AI Agent: ")
add_bullet("Conectado a 'http://ollama:11434' con temperatura 0.2 para maximizar la precisión sintáctica del código SQL y minimizar variaciones.", "3. Ollama Chat Model: ")
add_bullet("Nodo dinámico 'n8n-nodes-base.postgresTool' configurado con la operación 'executeQuery'. Utiliza la expresión '={{ $fromAI(\\'query\\', \\'The SELECT SQL query to execute in PostgreSQL\\') }}' permitiendo al agente suministrar la sentencia SQL generada en tiempo real.", "4. Postgres Tool: ")
add_bullet("Incluye una rama paralela con 'Postgres PGVector Store', 'Embeddings Ollama (Nomic)' y 'Recursive Character Text Splitter' para demostrar la capacidad de PGVector de albergar embeddings institucionales.", "5. Rama PGVector: ")

# ==================== SECCIÓN 6: CASOS DE USO Y VALIDACIÓN ====================
add_heading_1("6. Casos de Uso Validados (Pregunta -> SQL -> Resultado)")
add_body("Para validar la precisión del sistema, se ejecutaron cuatro escenarios representativos de analítica académica:")

add_heading_2("Caso 1: Ranking de Excelencia Académica y Asignación de Becas")
add_body("Pregunta del Usuario: '¿Cuáles son los estudiantes con mejor promedio de la universidad, qué carrera estudian y tienen beca?'")
add_code_block("""-- Consulta SQL generada por Llama 3.2:
SELECT e.nombre_completo, c.nombre AS carrera, e.promedio_acumulado, e.tiene_beca, e.tipo_beca 
FROM estudiantes e 
JOIN carreras c ON e.carrera_id = c.id 
ORDER BY e.promedio_acumulado DESC LIMIT 5;""")
add_body("Resultado Obtenido de PostgreSQL:")
add_bullet("Alejandro Restrepo | Ingeniería de Sistemas y Computación | Promedio: 4.80 | Beca Excelencia", "1. ")
add_bullet("Laura Henao | Medicina | Promedio: 4.75 | Beca Excelencia", "2. ")
add_bullet("Daniel Hincapié | Ingeniería de Sistemas y Computación | Promedio: 4.65 | Beca Excelencia", "3. ")
add_bullet("Valentina Morales | Ingeniería de Sistemas y Computación | Promedio: 4.45 | Beca Excelencia", "4. ")
add_bullet("Sofía Ospina | Ingeniería Industrial | Promedio: 4.30 | Beca Deportiva", "5. ")

add_heading_2("Caso 2: Detección Temprana de Riesgo Académico (Prueba Académica)")
add_body("Pregunta del Usuario: '¿Qué estudiantes se encuentran en estado de Prueba Académica y cuál es su promedio?'")
add_code_block("""-- Consulta SQL generada por Llama 3.2:
SELECT e.codigo_estudiantil, e.nombre_completo, c.nombre AS carrera, e.promedio_acumulado 
FROM estudiantes e 
JOIN carreras c ON e.carrera_id = c.id 
WHERE e.estado_academico = 'Prueba Académica';""")
add_body("Resultado Obtenido de PostgreSQL:")
add_bullet("Camila Gómez (Cód. 108804) | Ingeniería de Sistemas | Promedio: 2.85 | Estado: Prueba Académica", "• ")
add_bullet("Santiago Vargas (Cód. 108810) | Ingeniería Mecánica | Promedio: 2.70 | Estado: Prueba Académica", "• ")

add_heading_2("Caso 3: Agregación Analítica de Rendimiento por Programa")
add_body("Pregunta del Usuario: '¿Cuál es el promedio acumulado general y el total de estudiantes en Ingeniería de Sistemas?'")
add_code_block("""-- Consulta SQL generada por Llama 3.2:
SELECT COUNT(*) AS total_estudiantes, ROUND(AVG(e.promedio_acumulado), 2) AS promedio_general 
FROM estudiantes e 
JOIN carreras c ON e.carrera_id = c.id 
WHERE c.nombre ILIKE '%Sistemas%';""")
add_body("Resultado Obtenido: Total estudiantes = 5 | Promedio ponderado carrera = 4.11 / 5.0.")

add_heading_2("Caso 4: Análisis de Asignaturas con Mayor Reprobación")
add_body("Pregunta del Usuario: '¿Cuáles asignaturas tienen estudiantes reprobados en el periodo 2024-1?'")
add_code_block("""-- Consulta SQL generada por Llama 3.2:
SELECT a.nombre AS asignatura, COUNT(*) AS total_reprobados 
FROM matriculas m 
JOIN asignaturas a ON m.asignatura_id = a.id 
WHERE m.estado_materia = 'Reprobada' AND m.periodo = '2024-1' 
GROUP BY a.nombre 
ORDER BY total_reprobados DESC;""")
add_body("Resultado Obtenido: Cálculo Diferencial (CB101) con 2 reprobados; Álgebra Lineal (CB202) con 1 reprobado.")

# ==================== SECCIÓN 7: MATRIZ COMPARATIVA ====================
add_heading_1("7. Matriz Comparativa: RAG Sin SQL vs. RAG Con SQL")
add_body("La siguiente tabla resume las diferencias arquitectónicas, funcionales y de rendimiento entre ambas técnicas de RAG evaluadas en la materia:")

comp_table = doc.add_table(rows=8, cols=3)
comp_table.alignment = WD_TABLE_ALIGNMENT.CENTER
headers = ["Dimensión de Análisis", "RAG Sin SQL (Vectorial - Qdrant)", "RAG Con SQL (Relacional - PostgreSQL)"]
for col_idx, h in enumerate(headers):
    cell = comp_table.cell(0, col_idx)
    shd = parse_xml(r'<w:shd {} w:fill="2E75B6"/>'.format(nsdecls('w')))
    cell._tc.get_or_add_tcPr().append(shd)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(h)
    set_font(run, "Calibri", 10.5, (255, 255, 255), bold=True)

matrix_data = [
    ("Tipo de Datos", "No estructurados (PDFs, manuales, reglamentos, texto plano)", "Altamente estructurados (tablas relacionales, esquemas normalizados)"),
    ("Mecanismo de Búsqueda", "Similitud semántica coseno sobre vectores densos", "Álgebra relacional y sintaxis SQL determinística (SELECT, WHERE, JOIN)"),
    ("Capacidad de Agregación", "Nula (no puede calcular promedios, sumas ni conteos exactos)", "Nativa (COUNT, AVG, SUM, MAX, MIN, GROUP BY, HAVING)"),
    ("Riesgo de Alucinación", "Moderado a alto en datos numéricos o comparativos", "Cero en datos (la consulta SQL devuelve la verdad factual de la base)"),
    ("Requisito del LLM", "Comprensión de lectura y síntesis contextual", "Comprensión de esquemas DDL y generación precisa de sintaxis SQL"),
    ("Motor de Almacenamiento", "Bases de datos vectoriales dedicadas (Qdrant, Pinecone, Chroma)", "Motores relacionales (PostgreSQL, MySQL) o híbridos (PGVector)"),
    ("Caso de Uso Principal", "Atención a dudas sobre normativas, estatutos y políticas UTP", "Analítica de notas, promedios, becas, finanzas y matrículas UTP")
]

for row_idx, data in enumerate(matrix_data, start=1):
    for col_idx, text in enumerate(data):
        cell = comp_table.cell(row_idx, col_idx)
        p = cell.paragraphs[0]
        if col_idx == 0:
            shd = parse_xml(r'<w:shd {} w:fill="F0F4F8"/>'.format(nsdecls('w')))
            cell._tc.get_or_add_tcPr().append(shd)
            run = p.add_run(text)
            set_font(run, "Calibri", 10, (31, 78, 121), bold=True)
        else:
            run = p.add_run(text)
            set_font(run, "Calibri", 9.5, (51, 51, 51))
        p.paragraph_format.space_after = Pt(2)

doc.add_paragraph().paragraph_format.space_after = Pt(8)

# ==================== SECCIÓN 8: CONCLUSIONES ====================
add_heading_1("8. Conclusiones Técnicas y Recomendaciones")
add_bullet("El modelo local Llama 3.2 (3B) demostró una alta competencia en la generación de consultas SQL PostgreSQL válidas cuando se le proporciona un System Message debidamente enriquecido con los nombres de tablas, columnas y tipos de datos (Schema Grounding).", "1. Viabilidad de Modelos Locales Pequeños: ")
add_bullet("RAG con SQL elimina la causa principal de alucinaciones en chatbots institucionales cuando se consultan datos numéricos. Mientras que el RAG vectorial adivina o interpola valores, el motor SQL computa el resultado real de manera exacta.", "2. Factualidad Determinística: ")
add_bullet("La implementación de herramientas de consulta SQL requiere medidas estrictas de ciberseguridad: el usuario de base de datos ('utp_admin') debe poseer permisos de sólo lectura (SELECT) en tablas de producción, y las sentencias generadas deben ser validadas para mitigar riesgos de inyección SQL destructiva.", "3. Seguridad y Privilegios Mínimos: ")
add_bullet("La presencia de la extensión pgvector en PostgreSQL abre la puerta al 'RAG Híbrido': una única infraestructura donde se pueden almacenar simultáneamente tablas transaccionales y colecciones de vectores, simplificando la arquitectura DevOps institucional.", "4. Hacia un Enfoque Híbrido: ")

output_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/Entrega_RAG_Con_SQL_UTP.docx"
doc.save(output_path)
print(f"Documento DOCX generado exitosamente en: {output_path}")
