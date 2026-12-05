import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document()

# Page Margins (Normal: 1 inch = 2.54 cm)
sections = doc.sections
for section in sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

# Helper styles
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

def add_heading_3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, "Calibri", 11.5, (68, 114, 196), bold=True)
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

def add_callout(text, title="NOTA IMPORTANTE"):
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

# ==================== DOCUMENT CONTENT ====================

# Title
p_title = doc.add_paragraph()
p_title.paragraph_format.space_before = Pt(0)
p_title.paragraph_format.space_after = Pt(2)
r_inst = p_title.add_run("UNIVERSIDAD TECNOLÓGICA DE PEREIRA (UTP)\nFACULTAD DE INGENIERÍA\n")
set_font(r_inst, "Calibri", 12, (100, 100, 100), bold=True)

r_main_title = p_title.add_run("Automatizaciones y Low-Code | Tarea 2\n")
set_font(r_main_title, "Calibri", 18, (31, 78, 121), bold=True)

r_sub = p_title.add_run("Planteamiento del Problema de Investigación y Selección de Base de Datos para Machine Learning\nPredicción Temprana de la Deserción y Éxito Académico Universitario")
set_font(r_sub, "Calibri", 13, (80, 80, 80), italic=True)

# Metadata Table
meta_table = doc.add_table(rows=4, cols=2)
meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_data = [
    ("Estudiante:", "Daniel Hincapié"),
    ("Asignatura:", "Automatizaciones y Low-Code (UTP)"),
    ("Fecha:", "Noviembre 2026"),
    ("Enfoque Técnico:", "Aprendizaje Automático Supervisado (Clasificación Tabular)")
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

# Section 1
add_heading_1("1. Descripción de la Problemática, Contexto y Justificación")
add_heading_2("1.1 Contexto Institucional y Social")
add_body("La deserción universitaria representa uno de los desafíos estructurales más críticos para los sistemas de educación superior en Colombia y en América Latina. Según cifras consolidadas del Sistema para la Prevención de la Deserción en las Instituciones de Educación Superior (SPADIES) del Ministerio de Educación Nacional de Colombia (MEN), la tasa de abandono acumulada en programas de pregrado universitario supera el 40%, registrándose la mayor vulnerabilidad durante los primeros cuatro periodos académicos (primer y segundo año de carrera).")
add_body("Este fenómeno es de naturaleza multifactorial y responde a la convergencia de diversas dimensiones:")
add_bullet(" Brechas formativas en competencias básicas de razonamiento cuantitativo y lectoescritura, desajuste con el rigor universitario y reprobación de asignaturas iniciales de ciencias básicas (cálculo, física, álgebra).", bold_prefix="• Factores Académicos:")
add_bullet(" Dificultades financieras familiares, desempleo de los acudientes, falta de subsidios de sostenimiento o becas de matrícula y la necesidad prematura de vincularse al mercado laboral informal.", bold_prefix="• Factores Socioeconómicos:")
add_bullet(" Desorientación vocacional, desadaptación al entorno universitario, lejanía geográfica de la familia y carencia de redes de apoyo psicopedagógico oportunas.", bold_prefix="• Factores Personales y Psicosociales:")

add_heading_2("1.2 Justificación del Enfoque con Inteligencia Artificial")
add_body("Históricamente, los comités de permanencia y las dependencias de bienestar institucional de las universidades operan bajo un modelo reactivo: intervienen únicamente cuando el estudiante ya ha dejado de asistir a clases, ha cancelado asignaturas o acumula un promedio deficiente irreversible.")
add_body("El uso de Machine Learning (Aprendizaje Automático) permite transformar este enfoque hacia un paradigma preventivo y proactivo. Mediante el entrenamiento de algoritmos de clasificación sobre registros históricos institucionales, es posible identificar a tiempo qué estudiantes presentan alta probabilidad de deserción antes de que tomen la decisión de abandonar, permitiendo al equipo de bienestar activar tutorías focalizadas, alivios financieros y acompañamiento psicopedagógico temprano.")

# Section 2
add_heading_1("2. Pregunta Concreta de Investigación y Objetivos con IA")
add_heading_2("2.1 Pregunta de Investigación")
add_callout(
    "¿En qué medida un modelo de Machine Learning supervisado puede predecir con alta precisión el riesgo temprano de deserción estudiantil o bajo rendimiento académico en el primer año universitario, a partir de variables demográficas, socioeconómicas y del rendimiento académico inicial?",
    title="PREGUNTA CONCRETA DE INVESTIGACIÓN"
)

add_heading_2("2.2 Objetivo General")
add_body("Desarrollar y validar un modelo de aprendizaje automático supervisado de alta precisión y capacidad explicativa para clasificar a los estudiantes universitarios según su nivel de riesgo de deserción o probabilidad de graduación exitosa, optimizando los sistemas de alerta temprana institucional.")

add_heading_2("2.3 Objetivos Específicos")
add_bullet("Identificar las variables socioeconómicas y académicas que ejercen el mayor impacto sobre la permanencia estudiantil mediante técnicas de importancia de características (Feature Importance y valores SHAP).")
add_bullet("Entrenar y contrastar múltiples algoritmos de clasificación supervisada (Random Forest, XGBoost y Regresión Logística), optimizando métricas orientadas a la detección de la clase minoritaria (Recall en Dropout).")
add_bullet("Proponer una arquitectura de integración que permita consumir el modelo como servicio para alimentar tableros de control y automatizaciones en plataformas universitarias.")

# Section 3
add_heading_1("3. Base de Datos Real Seleccionada")
add_body("Para asegurar la validez empírica y reproducibilidad de la investigación, se ha seleccionado un conjunto de datos real, rigurosamente documentado y avalado por la comunidad científica internacional:")

# Dataset Table
ds_table = doc.add_table(rows=7, cols=2)
ds_table.alignment = WD_TABLE_ALIGNMENT.CENTER
ds_info = [
    ("Nombre del Dataset", "Predict Students' Dropout and Academic Success"),
    ("Repositorio Oficial", "UCI Machine Learning Repository (University of California, Irvine)"),
    ("Autores Académicos", "Mónica Valentim, Valentim Realinho, Jorge Machado, Mário V. Baptista (2021)"),
    ("Identificador DOI", "10.24432/C5MC89"),
    ("Enlace Oficial UCI", "https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success"),
    ("Disponibilidad Kaggle", "https://www.kaggle.com/datasets/thedevastator/higher-education-predictors-of-student-retention"),
    ("Dimensiones del Dataset", "4.424 registros (estudiantes) y 36 variables predictoras")
]
for i, (k, v) in enumerate(ds_info):
    c1, c2 = ds_table.cell(i, 0), ds_table.cell(i, 1)
    c1.width = Inches(2.2)
    c2.width = Inches(4.3)
    shd = parse_xml(r'<w:shd {} w:fill="F7F9FB"/>'.format(nsdecls('w')))
    c1._tc.get_or_add_tcPr().append(shd)
    r1 = c1.paragraphs[0].add_run(k)
    set_font(r1, "Calibri", 10.5, (31, 78, 121), bold=True)
    r2 = c2.paragraphs[0].add_run(v)
    set_font(r2, "Calibri", 10.5, (51, 51, 51))
    c1.paragraphs[0].paragraph_format.space_after = Pt(2)
    c2.paragraphs[0].paragraph_format.space_after = Pt(2)

doc.add_paragraph().paragraph_format.space_after = Pt(6)

add_body("El dataset recoge la trayectoria de estudiantes pertenecientes a una institución de educación superior en programas técnicos, tecnológicos y profesionales (como Agronomía, Enfermería, Gestión, Diseño y Tecnologías de la Información), consolidando datos al momento de ingreso y al cierre del primer y segundo semestre académico.")

# Section 4
add_heading_1("4. Variables del Estudio y Variable Objetivo (Target)")
add_heading_2("4.1 Variable Objetivo (Target / Variable a Predecir)")
add_body("La variable de salida del modelo es categórica y se denomina Target, la cual contiene tres estados excluyentes al final del periodo de observación:")
add_bullet(" El estudiante abandonó formalmente el programa universitario antes de graduarse. (Clase prioritaria para el sistema de alerta temprana).", bold_prefix="1. Dropout (Deserción):")
add_bullet(" El estudiante continúa cursando asignaturas de su plan de estudios con matrícula vigente.", bold_prefix="2. Enrolled (Matriculado en curso):")
add_bullet(" El estudiante completó satisfactoriamente la totalidad de créditos y obtuvo su título universitario.", bold_prefix="3. Graduate (Graduado):")

add_heading_2("4.2 Variables Predictoras (Features)")
add_body("Las 36 variables de entrada del modelo se agrupan en cuatro dimensiones clave:")
add_bullet(" Créditos matriculados, evaluados y aprobados en 1er y 2do semestre (Curricular units approved), promedio de notas en 1er y 2do semestre (Curricular units grade), puntaje de examen de ingreso a la universidad (Admission grade).", bold_prefix="• Dimensión de Rendimiento Académico:")
add_bullet(" Si cuenta con beca o auxilio de matrícula (Scholarship holder), si presenta mora financiera o deudas con la institución (Debtor), si sus pagos de matrícula están al día (Tuition fees up to date), y el nivel educativo y ocupación de los padres.", bold_prefix="• Dimensión Socioeconómica y Financiera:")
add_bullet(" Edad al momento de ingresar (Age at enrollment), género, desplazamiento forzado o movilidad geográfica (Displaced), y necesidades educativas especiales reconocidas.", bold_prefix="• Dimensión Demográfica e Individual:")
add_bullet(" Tasa de desempleo regional, tasa de inflación nacional y variación del Producto Interno Bruto (PIB) durante el periodo de estudio.", bold_prefix="• Dimensión Macroeconómica de Contexto:")

# Section 5
add_heading_1("5. Modelo de Aprendizaje Automático Propuesto y Justificación Técnica")
add_heading_2("5.1 Modelos Seleccionados: Random Forest y XGBoost")
add_body("Para este problema de clasificación tabular con datos mixtos (numéricos continuos, ordinales y categóricos binarios), se seleccionan algoritmos de ensamble basados en árboles de decisión: Random Forest como estimador de referencia robusto y XGBoost (Extreme Gradient Boosting) como modelo optimizado de gradiente.")

add_heading_2("5.2 Justificación Técnica")
add_bullet(" A diferencia de las redes neuronales densas que requieren escalamiento estricto y un volumen masivo de datos para no sobreajustar, los ensambles de árboles procesan variables continuas (calificaciones) y categóricas (becario: sí/no, deudor: sí/no) sin necesidad de supuestos de normalidad.", bold_prefix="1. Tratamiento Óptimo de Datos Tabulares Mixtos:")
add_bullet(" La deserción universitaria es un evento no lineal derivado de interacciones complejas (por ejemplo: la combinación de edad mayor a 25 años + estado deudor + 2 materias reprobadas en 1er semestre dispara el riesgo de forma exponencial). Los árboles de decisión segmentan estas particiones no lineales de forma natural.", bold_prefix="2. Captura de Interacciones No Lineales:")
add_bullet(" La clase Dropout es minoritaria en comparación con los estudiantes que continúan o se gradúan. Tanto Random Forest (class_weight='balanced') como XGBoost (scale_pos_weight) permiten penalizar más severamente los errores en la clase de deserción.", bold_prefix="3. Manejo del Desbalance de Clases:")
add_bullet(" En la analítica educativa institucional, la explicabilidad es un requisito ético. El modelo permite utilizar valores SHAP (SHapley Additive exPlanations) para que el tutor académico pueda ver el desglose exacto de por qué un estudiante recibió una alerta (ejemplo: '70% del riesgo atribuido a unidades curriculares reprobadas en 1er semestre y falta de beca').", bold_prefix="4. Explicabilidad y Transparencia (XAI):")

add_heading_2("5.3 Métricas de Evaluación Seleccionadas")
add_bullet(" Es la métrica rectora del proyecto. En retención estudiantil, el costo de un Falso Negativo (un estudiante en riesgo no detectado que finalmente abandona la universidad) es catastrófico, mientras que el costo de un Falso Positivo (ofrecerle apoyo adicional a quien no lo necesitaba con tanta urgencia) es fácilmente gestionable.", bold_prefix="• Recall (Sensibilidad) en la clase Dropout:")
add_bullet(" Media armónica entre precisión y cobertura para asegurar que el modelo no sacrifique el rendimiento global al buscar alta sensibilidad.", bold_prefix="• F1-Score Macro / Ponderado:")
add_bullet(" Evalúa la capacidad del modelo para ordenar probabilísticamente a los estudiantes según su riesgo en diferentes umbrales operativos.", bold_prefix="• ROC-AUC (Área Bajo la Curva ROC):")

# Section 6
add_heading_1("6. Conclusiones y Viabilidad Académica")
add_body("La propuesta planteada para la Universidad Tecnológica de Pereira (UTP) cumple rigurosamente con los criterios de relevancia investigativa, viabilidad técnica y pertinencia institucional:")
add_bullet("El conjunto de datos seleccionado proviene de un repositorio de acceso abierto oficial (UCI), está libre de valores nulos y cuenta con un tamaño representativo (4.424 muestras) perfecto para experimentación ágil.")
add_bullet("El enfoque no se limita a una predicción teórica, sino que está diseñado para alimentar automatizaciones de bajo código (Low-Code) que disparen alertas tempranas por correo o mensajería hacia los directores de programa y psicopedagogos.")
add_bullet("Se articula plenamente con los objetivos formativos del curso 'Automatizaciones y Low-Code', integrando analítica avanzada de datos con procesos reales de transformación digital universitaria.")

# Save
output_path = "/Users/macbook/.gemini/antigravity/scratch/reto-n8n-ollama/Entrega_Tarea2_Problema_ML_Desercion_Universitaria.docx"
doc.save(output_path)
print(f"Document saved successfully to {output_path}")
