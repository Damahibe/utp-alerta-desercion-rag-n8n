# UTP | Automatizaciones y Low-Code
## Tarea 2: Planteamiento del Problema de Investigación y Selección de Base de Datos para Machine Learning

---

### Datos del Estudiante y la Entrega
- **Institución:** Universidad Tecnológica de Pereira (UTP)
- **Facultad / Programa:** Ingeniería / Tecnologías de la Información
- **Curso:** Automatizaciones y Low-Code
- **Estudiante:** *[Nombre del Estudiante]*
- **Fecha:** Noviembre 2026
- **Área Temática:** Analítica Educativa y Aprendizaje Automático Supervisado

---

## 1. Descripción de la Problemática, Contexto y Justificación

### Contexto y Planteamiento del Problema
La deserción universitaria representa uno de los desafíos estructurales más críticos para los sistemas de educación superior en Colombia y América Latina. De acuerdo con el Sistema para la Prevención de la Deserción en las Instituciones de Educación Superior (**SPADIES**) del Ministerio de Educación Nacional de Colombia (MEN), la tasa de deserción acumulada en programas de pregrado supera el 40%, concentrándose el mayor volumen de abandonos durante los cuatro primeros semestres de la carrera.

Este fenómeno no obedece a un único factor, sino a una compleja interacción de dimensiones:
1. **Factores académicos:** Brechas en competencias previas de matemáticas y lectoescritura, dificultad de adaptación al rigor universitario y reprobación de asignaturas críticas iniciales.
2. **Factores socioeconómicos:** Dificultades financieras familiares, desempleo de los acudientes, falta de acceso a becas y la necesidad imperiosa de ingresar tempranamente al mercado laboral informal.
3. **Factores personales e institucionales:** Desorientación vocacional, desadaptación al entorno universitario y carencia de redes de apoyo psicopedagógico oportunas.

### Justificación
Tradicionalmente, las universidades han abordado la deserción de manera **reactiva**: las dependencias de bienestar institucional intervienen únicamente cuando el estudiante ya ha dejado de asistir, ha cancelado el semestre o acumula un promedio deficiente irreversible.

La aplicación de **Machine Learning (Aprendizaje Automático)** permite transformar este paradigma hacia un enfoque **preventivo y proactivo**. Mediante el entrenamiento de algoritmos supervisados sobre datos históricos, es posible predecir el riesgo de abandono de un estudiante desde sus primeros periodos académicos, permitiendo a las instituciones desplegar alertas tempranas, tutorías focalizadas, alivios socioeconómicos o asesoría vocacional antes de que ocurra la deserción definitiva.

---

## 2. Pregunta Concreta de Investigación y Objetivo con IA

### Pregunta Concreta de Investigación
> *¿En qué medida un modelo de Machine Learning supervisado puede predecir con alta precisión el riesgo temprano de deserción estudiantil o bajo rendimiento académico en el primer año universitario, a partir de variables demográficas, socioeconómicas y del rendimiento académico inicial?*

### Objetivo General
Desarrollar y evaluar un modelo de aprendizaje automático supervisado capaz de clasificar a los estudiantes universitarios en categorías de riesgo de deserción o probabilidad de graduación exitosa, optimizando la capacidad de alerta temprana de la institución.

### Objetivos Específicos
1. Identificar cuáles variables (socioeconómicas, notas iniciales, créditos aprobados, becas) ejercen el mayor peso predictivo sobre la deserción mediante técnicas de importancia de características (*Feature Importance* y valores *SHAP*).
2. Entrenar y comparar modelos de clasificación supervisada (como *Random Forest*, *XGBoost* y *Regresión Logística*), optimizando métricas orientadas a clases sensibles (sensibilidad / *Recall* en la clase `Dropout`).
3. Proponer un marco de integración del modelo predictivo en plataformas universitarias para alimentar alertas tempranas automatizadas.

---

## 3. Base de Datos Real Seleccionada

| Parámetro | Detalle |
| :--- | :--- |
| **Nombre del Dataset** | *Predict Students' Dropout and Academic Success* |
| **Fuente / Repositorio** | UCI Machine Learning Repository (Universidad de California en Irvine) |
| **Autores** | Mónica Valentim, Valentim Realinho, Jorge Machado, Mário V. Baptista (2021) |
| **Identificador DOI** | `10.24432/C5MC89` |
| **Enlace de Acceso Directo** | [https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success) |
| **Disponibilidad en Kaggle** | [Predict Student Dropout and Academic Success](https://www.kaggle.com/datasets/thedevastator/higher-education-predictors-of-student-retention) |
| **Volumen de Datos** | **4.424 registros (estudiantes)** y **36 atributos** |

### Descripción del Dataset
El conjunto de datos fue recopilado de una institución de educación superior politécnica para abordar el abandono y fracaso escolar. Los datos contienen información anónima sobre estudiantes matriculados en diversos grados (como Agronomía, Diseño, Educación, Enfermería, Gestión, Servicio Social y Tecnologías de la Información). 

Los registros integran información recopilada en tres momentos clave:
- Al momento de la matrícula (antecedentes escolares, estatus socioeconómico y datos demográficos).
- Al cierre del primer semestre (créditos matriculados, aprobados y calificaciones).
- Al cierre del segundo semestre (créditos matriculados, aprobados y calificaciones).

---

## 4. Estructura de Variables y Variable Objetivo (*Target*)

### Variable Objetivo (*Target*)
La variable a predecir se denomina `Target` y presenta tres estados posibles al final del periodo de observación:
- **`Dropout` (Deserción):** El estudiante abandonó definitivamente el programa. *(Clase de mayor interés para el sistema de alerta temprana)*.
- **`Enrolled` (Matriculado/En curso):** El estudiante continúa cursando asignaturas de forma regular.
- **`Graduate` (Graduado):** El estudiante completó satisfactoriamente su plan de estudios y obtuvo el título.

> [!NOTE]
> Para el planteamiento investigativo, puede abordarse como un problema de **clasificación multiclase** (3 categorías) o transformarse en **clasificación binaria** (`Dropout` = 1, `No-Dropout/Graduado` = 0) para maximizar la detección oportuna de estudiantes vulnerables.

### Variables Predictoras Útiles (Features)
El dataset cuenta con 36 variables explicativas, agrupadas en cuatro dimensiones fundamentales:

```
[ Variables Predictoras (36 atributos) ]
 ├── 1. Académicas de Primer y Segundo Semestre
 │    ├── Curricular units 1st sem (credited, enrolled, evaluations, approved, grade)
 │    └── Curricular units 2nd sem (credited, enrolled, evaluations, approved, grade)
 ├── 2. Antecedentes Académicos al Ingreso
 │    ├── Previous qualification & Previous qualification grade
 │    └── Admission grade (Puntaje en prueba de ingreso / Saber 11 equivalente)
 ├── 3. Socioeconómicas y de Financiación
 │    ├── Scholarship holder (Beneficiario de beca: 1 = Sí, 0 = No)
 │    ├── Debtor (En mora / Deuda financiera con la matrícula: 1 = Sí, 0 = No)
 │    ├── Tuition fees up to date (Matrícula al día: 1 = Sí, 0 = No)
 │    └── Mother's / Father's qualification & occupation (Nivel educativo y empleo de los padres)
 └── 4. Demográficas y Personales
      ├── Age at enrollment (Edad al momento de matricularse)
      ├── Gender (Género)
      ├── Displaced (Desplazado / Movilidad geográfica)
      └── Educational special needs (Necesidades educativas especiales)
```

---

## 5. Modelo de Aprendizaje Automático Propuesto y Justificación Técnica

### Modelos Seleccionados: *Random Forest Classifier* y *XGBoost*
Para este problema de analítica predictiva tabular se proponen algoritmos basados en ensambles de árboles de decisión: **Random Forest** como modelo base de alta estabilidad y **XGBoost (Extreme Gradient Boosting)** como modelo avanzado de alto rendimiento.

```mermaid
flowchart TD
    A["Datos del Estudiante\n(36 variables socio-académicas)"] --> B["Preprocesamiento\n(Escalado, Codificación y SMOTE)"]
    B --> C["Bosque de Árboles (Random Forest / XGBoost)"]
    C --> D1["Árbol 1: Análisis de Notas y Créditos"]
    C --> D2["Árbol 2: Análisis de Deudas y Becas"]
    C --> D3["Árbol N: Análisis Demográfico"]
    D1 & D2 & D3 --> E["Votación / Ensamble Ponderado"]
    E --> F{"Predicción Final:\n¿Riesgo de Deserción?"}
    F -->|Riesgo Alto| G["🚨 Alerta Temprana a Bienestar Universitario"]
    F -->|Riesgo Bajo| H["✅ Seguimiento Académico Estándar"]

    style A fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    style C fill:#ede7f6,stroke:#512da8,stroke-width:2px;
    style F fill:#fff3e0,stroke:#e65100,stroke-width:2px;
    style G fill:#ffebee,stroke:#c62828,stroke-width:2px;
    style H fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
```

### Justificación de la Elección del Modelo
1. **Apto para datos heterogéneos:** A diferencia de las redes neuronales profundas que requieren millones de datos y variables continuas normalizadas, los modelos de árboles manejan con gran solvencia variables continuas (calificaciones), ordinales (semestres) y categóricas binarias (deudor, becario).
2. **Capacidad de capturar no-linealidades:** La deserción rara vez se explica por un solo indicador; ocurre por combinaciones (ejemplo: *edad avanzada + deuda en matrícula + reprobación de 2 materias*). Los árboles de decisión capturan estas interacciones complejas de forma natural.
3. **Manejo del desbalance de clases:** En la vida universitaria, la mayoría de los estudiantes se gradúan o continúan inscritos, mientras que la deserción es la clase minoritaria. Modelos como Random Forest y XGBoost permiten ajustar parámetros de ponderación (`class_weight='balanced'` o `scale_pos_weight`) para no ignorar a los estudiantes en riesgo.
4. **Interpretabilidad y Explicabilidad (XAI):** En el contexto educativo y ético universitario, no basta con una predicción de "caja negra"; se debe explicar **por qué** un estudiante fue catalogado en riesgo. Mediante **valores SHAP** e importancia de características (*Gini Impurity*), el modelo le indica al tutor académico exactamente qué factores están afectando al estudiante (por ejemplo: *"el 70% del riesgo se atribuye al número de unidades no aprobadas en el primer semestre y al estado de deudor"*).

### Métricas de Evaluación Clave
- **Recall (Sensibilidad) en la clase `Dropout`:** Métrica primordial, ya que el costo de un *Falso Negativo* (un estudiante en riesgo no detectado que finalmente abandona la carrera) es infinitamente más alto que el de un *Falso Positivo* (brindarle apoyo adicional a un estudiante que no lo requería tanto).
- **F1-Score Ponderado / Macro:** Para asegurar un equilibrio integral entre precisión y cobertura sobre las tres clases.
- **ROC-AUC (Área Bajo la Curva ROC):** Para medir la capacidad de discriminación probabilística del clasificador en diferentes umbrales de decisión.

---

## 6. Conclusiones y Viabilidad Académica

El proyecto es **100% viable y ejecutable** dentro del marco del curso:
- La base de datos es pública, rigurosamente documentada, no tiene valores nulos y cuenta con el volumen ideal (4.424 filas) para ser entrenada rápidamente en Python (`scikit-learn`, `xgboost`) o plataformas Low-Code como Orange, KNIME o BigML.
- El impacto institucional es inmediato: responde a una necesidad real que vive la propia Universidad Tecnológica de Pereira (UTP) en sus comités de retención estudiantil.

---
*Documento estructurado como propuesta académica formal para el curso UTP Automatizaciones y Low-Code.*
