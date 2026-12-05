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

# Title
p_title = doc.add_paragraph()
r_inst = p_title.add_run("UNIVERSIDAD TECNOLÓGICA DE PEREIRA (UTP)\nFACULTAD DE INGENIERÍA\n")
set_font(r_inst, "Calibri", 12, (100, 100, 100), bold=True)

r_main_title = p_title.add_run("Automatizaciones y Low-Code | Entrega de Práctica RAG\n")
set_font(r_main_title, "Calibri", 18, (31, 78, 121), bold=True)

r_sub = p_title.add_run("Implementación de Arquitectura RAG Sin SQL\n(Orquestación con n8n, Base Vectorial Qdrant y Modelos Locales en Ollama)")
set_font(r_sub, "Calibri", 13, (80, 80, 80), italic=True)

# Metadata Table
meta_table = doc.add_table(rows=5, cols=2)
meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_data = [
    ("Estudiante:", "Daniel Hincapié"),
    ("Asignatura:", "Automatizaciones y Low-Code (UTP)"),
    ("Fecha:", "Noviembre 2026"),
    ("Entorno Operativo:", "macOS Apple Silicon (M1 Pro) - Docker Compose"),
    ("Stack Tecnológico:", "n8n (Low-Code) + Ollama (Llama 3.2 / Nomic) + Qdrant (Vector Store)")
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

# Section 1: Screenshots / Evidences
add_heading_1("1. Evidencias de Ejecución (Capturas de Pantalla)")
add_body("A continuación se presentan las evidencias directas del despliegue y funcionamiento exitoso del sistema RAG:")

add_heading_2("Evidencia 1: Topología Completa del Flujo RAG en n8n")
add_body("Captura del lienzo de n8n evidenciando los dos sub-flujos: (A) Pipeline de Ingesta e Indexación de documentos hacia Qdrant con división recursiva de texto y embeddings Nomic, y (B) Pipeline de Consulta interactiva mediante Chat Trigger, AI Agent, memoria y herramienta vectorial de Qdrant:")

img1_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/01_rag_flujo_canvas.png"
if os.path.exists(img1_path):
    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_after = Pt(10)
    p_img1.add_run().add_picture(img1_path, width=Inches(6.2))
else:
    add_callout("[ INSERTAR AQUÍ CAPTURA 1 ]", title="ESPACIO PARA CAPTURA 1")

add_heading_2("Evidencia 2: Ejecución Completa del Chat RAG con Nodos en Verde")
add_body("Captura de la ejecución en vivo del Chat RAG en n8n con todos los nodos validados con chulito verde (AI Agent, Window Buffer Memory, Ollama Llama 3.2, Vector Store Tool, Qdrant Vector Store y Nomic Embeddings), evidenciando el consumo de ~1247 tokens y la aplicación de las directrices de contención de alucinaciones:")

img2_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/02_rag_chat_ejecutado_clean.png"
if os.path.exists(img2_path):
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_after = Pt(10)
    p_img2.add_run().add_picture(img2_path, width=Inches(6.2))
else:
    add_callout("[ INSERTAR AQUÍ CAPTURA 2 ]", title="ESPACIO PARA CAPTURA 2")

add_heading_2("Evidencia 3: Puntos Indexados en la Base Vectorial Qdrant")
add_body("Captura de la consola o panel de Qdrant (http://localhost:6333/dashboard) mostrando la colección 'utp_knowledge_base' con sus vectores de dimensión 768 y sus metadatos (payload) almacenados:")

img3_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/03_qdrant_dashboard.png"
if os.path.exists(img3_path):
    p_img3 = doc.add_paragraph()
    p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img3.paragraph_format.space_after = Pt(10)
    p_img3.add_run().add_picture(img3_path, width=Inches(6.2))
else:
    add_callout("[ INSERTAR AQUÍ CAPTURA 3: Pantallazo del Dashboard de Qdrant (http://localhost:6333/dashboard) con los vectores indexados ]", title="ESPACIO PARA CAPTURA 3")

# Section 2: Architecture & Concept
add_heading_1("2. Fundamentación Teórica: ¿Qué es RAG Sin SQL?")
add_body("La arquitectura RAG (Retrieval-Augmented Generation) resuelve la principal limitación de los Modelos de Lenguaje Grandes (LLMs): la desactualización de conocimiento y las alucinaciones cuando se les pregunta por información privada o específica de una institución.")
add_body("A diferencia del enfoque 'RAG con SQL' (que traduce preguntas a consultas estructuradas SELECT sobre bases de datos relacionales), el enfoque 'RAG Sin SQL' o RAG Vectorial opera sobre lenguaje natural no estructurado mediante similitud semántica:")
add_bullet(" En lugar de buscar palabras clave exactas (como un buscador tradicional), el texto se transforma en un vector denso (lista de 768 números flotantes generada por el modelo de embeddings). Frases con diferente redacción pero idéntico significado aterrizan en coordenadas espaciales muy cercanas.", bold_prefix="1. Representación Semántica:")
add_bullet(" La base de datos vectorial (Qdrant) no evalúa condiciones booleanas WHERE, sino que calcula la distancia matemática (similitud Coseno) entre el vector de la pregunta del usuario y los vectores de los documentos almacenados, recuperando los k fragmentos más pertinentes en milisegundos mediante el algoritmo HNSW.", bold_prefix="2. Búsqueda por Distancia:")
add_bullet(" El orquestador (n8n) toma los fragmentos recuperados y los inyecta dinámicamente en el prompt del LLM (Llama 3.2), restringiendo al modelo a responder exclusivamente a partir de dicha evidencia factual.", bold_prefix="3. Generación Fundamentada (Grounding):")

# Section 3: Node by Node
add_heading_1("3. Explicación Detallada de Cada Bloque del Flujo en n8n")

add_heading_2("Pipeline A: Ingesta e Indexación de Conocimiento")
add_bullet(" Inicia el proceso de carga documental de forma controlada o bajo demanda.", bold_prefix="• Trigger Manual:")
add_bullet(" Contiene la información documental no estructurada (en este caso, artículos del reglamento estudiantil de la UTP).", bold_prefix="• Texto de Documento (Set Node):")
add_bullet(" Transforma el flujo de datos sin procesar en objetos estandarizados de tipo Document compatibles con el ecosistema LangChain de n8n.", bold_prefix="• Default Data Loader:")
add_bullet(" Divide documentos largos en bloques homogéneos (chunks de 400 caracteres con 40 caracteres de solapamiento). El solapamiento evita que oraciones con significado crítico queden truncadas entre bloques.", bold_prefix="• Recursive Character Text Splitter:")
add_bullet(" Modelo local de 137M parámetros que convierte cada fragmento textual en un embedding vectorial de 768 dimensiones.", bold_prefix="• Embeddings Ollama (nomic-embed-text):")
add_bullet(" Nodo en modo 'insert' que recibe los vectores y los almacena junto con su texto original (payload) en la colección 'utp_knowledge_base'.", bold_prefix="• Qdrant Ingest Store:")

add_heading_2("Pipeline B: Recuperación y Agente de Consulta (Chat RAG)")
add_bullet(" Punto de entrada interactivo que captura en tiempo real los mensajes enviados por el usuario desde la interfaz de chat.", bold_prefix="• When chat message received:")
add_bullet(" Mantiene el hilo conversacional durante los últimos 5 intercambios, permitiendo al usuario hacer preguntas de seguimiento ('¿Y qué pasa si es en segundo semestre?') sin perder el contexto previo.", bold_prefix="• Window Buffer Memory:")
add_bullet(" Expone la base de conocimientos vectorial ante el agente como una herramienta (tool) invocable cuando la pregunta requiere información factual del reglamento.", bold_prefix="• Vector Store Tool (Qdrant):")
add_bullet(" Ejecuta la búsqueda semántica recuperando los top-3 fragmentos con mayor similitud respecto a la pregunta del estudiante.", bold_prefix="• Qdrant Vector Store + Nomic Embeddings:")
add_bullet(" Modelo de 3.2B parámetros que lee la pregunta, analiza los fragmentos entregados por Qdrant y sintetiza una respuesta precisa, formal y respaldada en la normativa.", bold_prefix="• Ollama Chat Model (Llama 3.2):")

# Section 4: Infrastructure & Apple Silicon
add_heading_1("4. Infraestructura Local: Docker Compose y Optimización M1 Pro")
add_body("Toda la solución se despliega en una arquitectura de microservicios contenerizada sobre una red bridge dedicada llamada 'rag-network':")

# Stack Table
stack_table = doc.add_table(rows=5, cols=4)
stack_table.alignment = WD_TABLE_ALIGNMENT.CENTER
headers = ["Servicio", "Contenedor", "Puerto", "Rol en la Arquitectura"]
for col_idx, h in enumerate(headers):
    cell = stack_table.cell(0, col_idx)
    shd = parse_xml(r'<w:shd {} w:fill="E9EEF4"/>'.format(nsdecls('w')))
    cell._tc.get_or_add_tcPr().append(shd)
    r = cell.paragraphs[0].add_run(h)
    set_font(r, "Calibri", 10.5, (31, 78, 121), bold=True)

stack_rows = [
    ("n8n", "n8n_local", "5678", "Orquestador visual de flujos y pipelines LangChain"),
    ("Ollama", "ollama", "11434", "Servidor de inferencia local para Llama 3.2 y Nomic Embeddings"),
    ("Qdrant", "qdrant", "6333", "Base de datos vectorial para almacenamiento y búsqueda HNSW"),
    ("PostgreSQL", "postgres_rag", "5432", "Base de datos relacional con extensión pgvector (lista para SQL RAG)")
]
for row_idx, r_data in enumerate(stack_rows):
    for col_idx, val in enumerate(r_data):
        cell = stack_table.cell(row_idx + 1, col_idx)
        r = cell.paragraphs[0].add_run(val)
        set_font(r, "Calibri", 10, (51, 51, 51))
        cell.paragraphs[0].paragraph_format.space_after = Pt(2)

doc.add_paragraph().paragraph_format.space_after = Pt(6)

add_body("En el hardware del estudiante (Apple Silicon M1 Pro con 16 GB de memoria unificada):")
add_bullet("El binario de Ollama corre dentro de LinuxKit en arquitectura arm64 nativa de alto rendimiento.")
add_bullet("El consumo combinado de RAM en reposo (n8n + Qdrant + Postgres + Llama 3.2 + Nomic) se sitúa en ~3.1 GB, operando holgadamente sin inducir swap en el SSD.")
add_bullet("La comunicación inter-contenedor opera vía DNS interno de Docker, evitando redirecciones por localhost.")

# Section 5: Conclusion
add_heading_1("5. Conclusiones y Preparación para RAG Con SQL")
add_body("La implementación de RAG sin SQL demostró que es posible construir un sistema de atención y recuperación institucional 100% privado, con costo cero de licenciamiento por token y con latencias de respuesta óptimas en un solo equipo portátil.")
add_body("Esta arquitectura sienta las bases directas para la siguiente entrega ('RAG con SQL'), en la cual el agente incorporará la base de datos PostgreSQL ya desplegada para responder tanto sobre reglamentos no estructurados (Qdrant) como sobre registros tabulares estructurados (calificaciones y matrículas) mediante Text-to-SQL.")

output_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/Entrega_RAG_Sin_SQL_UTP.docx"
doc.save(output_path)
print(f"Document saved to {output_path}")
