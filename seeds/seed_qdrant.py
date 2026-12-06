import urllib.request
import json

OLLAMA_URL = "http://localhost:11434/api/embeddings"
QDRANT_URL = "http://localhost:6333/collections/utp_knowledge_base/points"

documents = [
    {
        "title": "Reglamento Estudiantil UTP - Escala de Calificaciones",
        "text": "En la Universidad Tecnológica de Pereira (UTP), la escala de calificaciones académicas es numérica de cero punto cero (0.0) a cinco punto cero (5.0). La nota mínima aprobatoria para cualquier asignatura de pregrado es tres punto cero (3.0). Un estudiante con promedio ponderado inferior a 3.0 en el semestre entra en periodo de prueba académica."
    },
    {
        "title": "Reglamento Estudiantil UTP - Cancelación de Asignaturas",
        "text": "Los estudiantes de la UTP tienen derecho a cancelar hasta dos (2) asignaturas por semestre académico, siempre y cuando no queden matriculados en menos de ocho (8) créditos. El plazo máximo para cancelar asignaturas vence al finalizar la semana ocho (8) del calendario académico oficial."
    },
    {
        "title": "Bienestar Universitario UTP - Prevención de Deserción y Becas",
        "text": "La Vicerrectoría de Responsabilidad Social y Bienestar Universitario de la UTP ofrece el programa de Alivio Socioeconómico y Becas de Matrícula para estudiantes en vulnerabilidad económica. Los estudiantes beneficiarios de beca deben mantener un promedio acumulado superior a 3.5 y no incurrir en faltas disciplinarias para conservar el beneficio."
    },
    {
        "title": "Requisitos de Grado UTP",
        "text": "Para optar al título profesional en la UTP, el estudiante debe haber aprobado el 100% de los créditos del plan de estudios, acreditar suficiencia en una segunda lengua (mínimo nivel B1 según el MCER), presentar la prueba de estado Saber Pro y sustentar satisfactoriamente el trabajo de grado o práctica profesional."
    }
]

points = []
for i, doc in enumerate(documents):
    req_data = json.dumps({"model": "nomic-embed-text", "prompt": doc["text"]}).encode('utf-8')
    req = urllib.request.Request(OLLAMA_URL, data=req_data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        embedding = res["embedding"]
        points.append({
            "id": i + 1,
            "vector": embedding,
            "payload": {
                "pageContent": doc["text"],
                "text": doc["text"],
                "content": doc["text"],
                "title": doc["title"],
                "metadata": {
                    "title": doc["title"]
                }
            }
        })

qdrant_data = json.dumps({"points": points}).encode('utf-8')
qdrant_req = urllib.request.Request(QDRANT_URL, data=qdrant_data, headers={"Content-Type": "application/json"}, method="PUT")
with urllib.request.urlopen(qdrant_req) as resp:
    res = json.loads(resp.read().decode('utf-8'))
    print("Qdrant points re-seeded with pageContent:", res)
