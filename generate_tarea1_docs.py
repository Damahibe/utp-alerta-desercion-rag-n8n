import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

doc = docx.Document()

# Margins 1 inch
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

def add_body(text, bold_prefix=""):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        set_font(r1, "Calibri", 11, (30, 30, 30), bold=True)
    r2 = p.add_run(text)
    set_font(r2, "Calibri", 11, (51, 51, 51))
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

# Title
p_title = doc.add_paragraph()
r_inst = p_title.add_run("UNIVERSIDAD TECNOLÓGICA DE PEREIRA (UTP)\nFACULTAD DE INGENIERÍA\n")
set_font(r_inst, "Calibri", 12, (100, 100, 100), bold=True)

r_main_title = p_title.add_run("Automatizaciones y Low-Code | Reto Práctico\n")
set_font(r_main_title, "Calibri", 18, (31, 78, 121), bold=True)

r_sub = p_title.add_run("Resumen Diario Ejecutivo de Correos con n8n, Ollama (Llama 3.2) y Gmail")
set_font(r_sub, "Calibri", 13, (80, 80, 80), italic=True)

# Metadata Table
meta_table = doc.add_table(rows=4, cols=2)
meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_data = [
    ("Estudiante:", "Daniel Hincapié"),
    ("Correo:", "danielhincapie25@gmail.com"),
    ("Asignatura:", "Automatizaciones y Low-Code (UTP)"),
    ("Fecha:", "Noviembre 2026")
]
for i, (k, v) in enumerate(meta_data):
    c1, c2 = meta_table.cell(i, 0), meta_table.cell(i, 1)
    c1.width = Inches(2.0)
    c2.width = Inches(4.5)
    r1 = c1.paragraphs[0].add_run(k)
    set_font(r1, "Calibri", 10.5, (31, 78, 121), bold=True)
    r2 = c2.paragraphs[0].add_run(v)
    set_font(r2, "Calibri", 10.5, (51, 51, 51))
    c1.paragraphs[0].paragraph_format.space_after = Pt(2)
    c2.paragraphs[0].paragraph_format.space_after = Pt(2)

doc.add_paragraph().paragraph_format.space_after = Pt(8)

# Section 1: Screenshots
add_heading_1("1. Evidencias de Ejecución Exitosa")
add_heading_2("Evidencia 1: Flujo en n8n Ejecutado con Éxito (Nodos en Verde)")
add_body("Lienzo de trabajo en n8n evidenciando la ejecución de punta a punta: el disparador, la extracción de 15 correos de Gmail, la agregación, el procesamiento mediante el AI Agent conectado a Ollama (llama3.2) y el envío final del correo con chulito verde en cada bloque:")

p_img1 = doc.add_paragraph()
p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_img1.paragraph_format.space_after = Pt(10)
p_img1.add_run().add_picture("/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/01_n8n_flujo_exitoso.png", width=Inches(6.2))

add_heading_2("Evidencia 2: Correo Electrónico Recibido en Gmail con el Resumen")
add_body("Bandeja de entrada de Gmail mostrando la recepción del correo automático con el asunto '📬 Resumen Diario Ejecutivo de Correos - 2026-11-07', conteniendo el análisis estructurado de los 15 correos analizados:")

p_img2 = doc.add_paragraph()
p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_img2.paragraph_format.space_after = Pt(10)
p_img2.add_run().add_picture("/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/capturas/02_gmail_correo_resumen.png", width=Inches(6.2))

# Section 2: Explanation
add_heading_1("2. Explicación Sencilla de Cada Bloque del Flujo")
add_bullet(" Es el interruptor o despertador del flujo. Permite que la tarea se inicie de forma automática todos los días a las 8:00 AM (usando un programador tipo Cron) o de forma manual bajo demanda.", bold_prefix="1. Schedule Trigger / Manual Trigger:")
add_bullet(" Se conecta de forma segura a la cuenta de Google mediante OAuth2 y descarga los correos recientes (en esta ejecución: 15 mensajes). Extrae el remitente, asunto, fecha y fragmento del cuerpo.", bold_prefix="2. Gmail (Get many messages):")
add_bullet(" n8n normalmente procesa elementos uno a uno. Si pasáramos los correos sueltos, la IA redactaría 15 resúmenes individuales y mandaría 15 correos. Aggregate empaqueta todos los correos en una sola lista para que la IA los analice juntos.", bold_prefix="3. Aggregate (Agrupador):")
add_bullet(" Es el cerebro inteligente. El AI Agent organiza el razonamiento y se apoya en Ollama (con el modelo llama3.2 corriendo de forma 100% local en Docker). Lee los correos, extrae asuntos críticos, tareas y redacta el informe sin enviar información a la nube ni generar costos.", bold_prefix="4. AI Agent + Ollama Chat Model:")
add_bullet(" Recibe el informe generado por la IA y redacta un nuevo correo dirigido a la cuenta del usuario (danielhincapie25@gmail.com) con el resumen diario.", bold_prefix="5. Gmail (Send a message):")

# Section 3: Prompt Engineering
add_heading_1("3. Análisis Detallado del Prompt del AI Agent")
add_body("El prompt implementa buenas prácticas de ingeniería de prompts (Role-Task-Context-Constraint):")
add_bullet(" Se instruye al modelo a comportarse como un 'Asistente Ejecutivo de Inteligencia Artificial especializado en productividad y gestión de correo electrónico', adoptando un tono formal, sobrio y conciso.", bold_prefix="A. Rol Asignado a la IA:")
add_bullet(" Se definen 4 secciones fijas: (1) Asuntos Urgentes y Acciones Inmediatas, (2) Resumen Temático por Proyecto/Remitente, (3) Plan de Acción To-Do List, y (4) Avisos Informativos Secundarios. Si no hay asuntos urgentes, se le exige explícitamente no inventarlos.", bold_prefix="B. Tareas y Reglas:")
add_bullet(" Mediante la expresión JavaScript {{ JSON.stringify($json.emails || $json.data) }}, n8n toma dinámicamente la lista de correos del nodo anterior y la inyecta en el prompt en tiempo de ejecución, haciendo el flujo 100% escalable y reutilizable.", bold_prefix="C. Inyección Dinámica:")

# Section 4: Infrastructure
add_heading_1("4. Infraestructura Técnica Local: Red Docker (rag-network)")
add_body("Se utilizó una red bridge compartida en Docker denominada 'rag-network' que comunica a los contenedores n8n_local, ollama y qdrant.")
add_body("Dentro de esta red, Docker incluye un servidor DNS interno que permite resolver el nombre de los contenedores directamente. Por esa razón, en n8n la URL de conexión hacia Ollama se configura como http://ollama:11434 (en lugar de localhost, que apuntaría a n8n mismo).")
add_body("Ventajas de la solución local frente a OpenAI: costo $0 USD, privacidad total de los datos personales (los correos nunca salen del Mac) y funcionamiento continuo sin dependencia de APIs externas comerciales.")

output_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/Entrega_Reto_n8n_Ollama.docx"
doc.save(output_path)
print(f"Document saved to {output_path}")
