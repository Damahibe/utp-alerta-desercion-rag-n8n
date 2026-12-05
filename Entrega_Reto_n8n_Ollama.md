# UTP | Automatizaciones y Low-Code
## Reto Práctico: Resumen Ejecutivo Diario de Correos con n8n, Ollama y Gmail

---

### Datos del Estudiante y la Entrega
- **Institución:** Universidad Tecnológica de Pereira (UTP)
- **Facultad / Programa:** Ingeniería / Tecnologías de la Información
- **Asignatura:** Automatizaciones y Low-Code
- **Estudiante:** Daniel Hincapié
- **Correo Electrónico:** `danielhincapie25@gmail.com`
- **Fecha de Entrega:** Noviembre 2026
- **Entregable:** Informe del Reto Práctico n8n + LLM Local (Ollama - Llama 3.2) + Integración Gmail

---

## 1. Evidencias de Ejecución Exitosa (Capturas de Pantalla)

A continuación se presentan las evidencias directas del funcionamiento de punta a punta de la automatización en el entorno local:

### Evidencia 1: Flujo en n8n Ejecutado con Éxito (Todos los Nodos en Verde)
*Vista del lienzo de n8n donde se observa la ejecución completa con chulito verde en cada nodo: el disparador horario, la obtención de 15 correos de Gmail, la agregación de datos, el procesamiento mediante el AI Agent conectado al modelo local Ollama (`llama3.2`) y el envío del correo.*

![Flujo Exitoso en n8n](./capturas/01_n8n_flujo_exitoso.png)

---

### Evidencia 2: Correo Electrónico Recibido en Gmail con el Resumen Ejecutivo
*Vista de la bandeja de entrada de Gmail con el correo recibido bajo el asunto `📬 Resumen Diario Ejecutivo de Correos - 2026-11-07`, conteniendo el análisis estructurado de los 15 correos procesados por Ollama, clasificados en Asuntos Urgentes, Resumen Temático, Síntesis y Tareas.*

![Correo Recibido en Gmail](./capturas/02_gmail_correo_resumen.png)

---

## 2. Explicación Sencilla de Cada Bloque del Flujo

Este flujo de trabajo (*workflow*) resuelve el problema de la sobrecarga de información diaria en la bandeja de entrada mediante una arquitectura *Low-Code* modular:

```mermaid
flowchart LR
    A["⏰ Trigger\n(Manual / Horario)"] --> B["📥 Gmail\n(Get Messages)"]
    B --> C["📦 Aggregate\n(Agrupar Datos)"]
    C --> D["🧠 AI Agent\n(Analista)"]
    E["🦙 Ollama Model\n(llama3.2)"] -.-> D
    D --> F["📤 Gmail\n(Send Summary)"]

    style A fill:#e1f5fe,stroke:#0288d1,stroke-width:2px;
    style B fill:#fce4ec,stroke:#c2185b,stroke-width:2px;
    style C fill:#ede7f6,stroke:#512da8,stroke-width:2px;
    style D fill:#e8f5e9,stroke:#388e3c,stroke-width:2px;
    style E fill:#fff3e0,stroke:#f57c00,stroke-width:2px;
    style F fill:#fce4ec,stroke:#c2185b,stroke-width:2px;
```

### 1. `Schedule Trigger` / `When clicking 'Test step'` (Disparador)
- **¿Qué hace en palabras sencillas?** Es el interruptor o despertador del flujo. Permite que la tarea se inicie automáticamente todos los días a las 8:00 AM (usando el programador horario tipo Cron) o bien bajo demanda cuando el usuario presiona el botón de prueba para verificar que todo funciona.

### 2. `Gmail (Get many messages)` (Lectura de Bandeja de Entrada)
- **¿Qué hace en palabras sencillas?** Se conecta de forma segura a la cuenta de Google del usuario mediante OAuth2 y descarga los correos más recientes (en este caso, 15 mensajes recibidos en las últimas 24 horas). De cada correo extrae el remitente, asunto, fecha y un fragmento o resumen del contenido (`snippet`).

### 3. `Aggregate` (Agrupador de Información)
- **¿Qué hace en palabras sencillas?** n8n procesa normalmente los datos elemento por elemento (un correo a la vez). Si pasáramos los correos sueltos a la Inteligencia Artificial, el modelo generaría 15 resúmenes individuales y enviaría 15 correos distintos. El nodo **Aggregate** empaqueta todos los correos en una sola lista o paquete consolidado para que la IA pueda analizarlos todos juntos de un solo vistazo.

### 4. `AI Agent` + `Ollama Chat Model` (Cerebro Inteligente Local)
- **¿Qué hace en palabras sencillas?** Es el centro analítico del flujo:
  - **AI Agent:** Recibe las instrucciones (prompt) y organiza el razonamiento necesario para clasificar la información y armar el reporte.
  - **Ollama Chat Model:** Es el modelo de lenguaje de Inteligencia Artificial de código abierto (en este caso, `llama3.2`) que corre **100% de forma local en nuestra máquina** dentro de un contenedor Docker. Lee el paquete de correos, identifica prioridades y redacta el informe en formato Markdown/HTML sin enviar información privada a servidores de terceros ni generar costos por token.

### 5. `Gmail (Send a message)` (Envío del Reporte Final)
- **¿Qué hace en palabras sencillas?** Toma el texto estructurado producido por la IA y redacta un nuevo correo electrónico dirigido a la propia cuenta del usuario (`danielhincapie25@gmail.com`). En el asunto incluye la fecha del día y en el cuerpo inserta el informe visualmente formateado, completando la automatización de punta a punta.

---

## 3. Análisis Detallado del Prompt del AI Agent

El prompt es el conjunto de directrices que programan el comportamiento del modelo de lenguaje. En este flujo se diseñó específicamente bajo buenas prácticas de ingeniería de prompts (*Role-Task-Context-Constraint*):

```
Eres un Asistente Ejecutivo de Inteligencia Artificial de alto nivel especializado en productividad y gestión de correo electrónico.

A continuación tienes los correos recibidos recientemente en formato estructurado:
{{ JSON.stringify($json.emails || $json.data || $input.all()) }}

Tu objetivo es realizar un análisis exhaustivo y redactar un informe diario ejecutivo en formato HTML/Markdown limpio y profesional en español.

Estructura obligatoria del informe:
...
```

### A. Rol Asignado a la Inteligencia Artificial
- Se define al modelo como un **"Asistente Ejecutivo de Inteligencia Artificial especializado en productividad y gestión de correo electrónico"**.
- **Propósito:** Al situar al modelo en este rol, la IA adopta un tono sobrio, analítico, formal y orientado a la acción ejecutiva, evitando respuestas vagas, conversacionales o explicaciones innecesarias sobre su funcionamiento interno.

### B. Instrucciones y Tareas Específicas Solicitadas
Se exige una categorización estricta en cuatro bloques temáticos:
1. **🚨 Asuntos Urgentes y Acciones Inmediatas:** Obliga al modelo a priorizar solicitudes críticas, entregas con fecha límite inminente o problemas que no admiten espera. Si no existen, se le instruye explícitamente escribir: *"No se identificaron asuntos urgentes que requieran atención inmediata"*, evitando que el modelo invente urgencias (*alucinación*).
2. **📌 Resumen Temático:** Agrupa correos por proyectos o remitentes para ofrecer un panorama rápido de 1 a 2 líneas por tema.
3. **📋 Plan de Acción / To-Do List:** Extrae compromisos y tareas pendientes en formato de lista de chequeo para facilitar el seguimiento del día.
4. **💡 Avisos Informativos y Notificaciones:** Separa el correo secundario (confirmaciones de plataformas, avisos bancarios informativos, suscripciones) del contenido verdaderamente importante.

### C. Inyección Dinámica de Datos (`{{ $json... }}`)
En n8n, las llaves dobles `{{ ... }}` representan **expresiones JavaScript evaluadas en tiempo de ejecución**.
- **Expresión utilizada:**
  ```javascript
  {{ JSON.stringify($json.emails || $json.data || $input.all()) }}
  ```
- **¿Cómo funciona?**
  1. `$json.emails`: Hace referencia a la propiedad creada por el nodo **Aggregate**, la cual contiene la matriz (array) de todos los correos recopilados.
  2. `JSON.stringify(...)`: Convierte la estructura de objetos de JavaScript en una cadena de texto plana con formato legible (JSON) para que el modelo de lenguaje de Ollama pueda leerlo en su contexto sin truncar campos.
  3. Operador lógico `||`: Ofrece mecanismos de respaldo (*fallbacks*) hacia `$json.data` o `$input.all()` para garantizar que el prompt nunca quede vacío ante variaciones en la salida del nodo anterior.
  4. Gracias a esta inyección dinámica, el flujo es **completamente reutilizable**: no importa cuántos correos lleguen cada mañana ni de quién provengan, el prompt se llena automáticamente con la información exacta del día.

---

## 4. Infraestructura Técnica Local: Red Compartida Docker (`rag-network`)

Para garantizar que los servicios se comuniquen de forma aislada y eficiente sin exponer puertos innecesarios a Internet, se utiliza una red de tipo bridge en Docker:

```
[ Red Compartida Docker: "rag-network" ]
 ├── Contenedor: n8n_local   (Puerto 5678)
 ├── Contenedor: ollama      (Puerto 11434)
 └── Contenedor: qdrant      (Puertos 6333 / 6334 - Base Vectorial)
```

### ¿Por qué la URL de Ollama en n8n es `http://ollama:11434`?
Dentro de una red Docker compartida (`rag-network`), Docker implementa un **servidor DNS interno integrado**. 
- Cada contenedor puede resolver a los demás contenedores utilizando su propio **nombre de servicio o de contenedor** (`ollama`) en lugar de depender de una dirección IP cambiante.
- Si colocáramos `localhost`, n8n intentaría buscar a Ollama dentro de sí mismo (fallando con error de conexión). Al estar ambos dentro de la red `rag-network`, la comunicación interna directa es `http://ollama:11434`.

### Ventajas de Usar Ollama (Local) vs OpenAI / GPT-4o (Nube)
| Criterio | Ollama Local (`llama3.2`) | Proveedor en la Nube (OpenAI / GPT-4o) |
| :--- | :--- | :--- |
| **Privacidad de Datos** | **100% Privado:** Los correos nunca salen del Mac. Cumple con normativas de protección de datos personales. | Los correos se transmiten por Internet a servidores externos. |
| **Costo Económico** | **\$0 USD:** No requiere tarjeta de crédito, suscripciones ni pago por tokens. | Requiere saldo prepagado en la API y cobra por cada token procesado. |
| **Disponibilidad** | Funciona de manera autónoma incluso con cortes de conexión a la API externa. | Depende de la latencia y disponibilidad de la API comercial. |

---
*Informe académico elaborado para la entrega del curso Automatizaciones y Low-Code - Universidad Tecnológica de Pereira (UTP).*
