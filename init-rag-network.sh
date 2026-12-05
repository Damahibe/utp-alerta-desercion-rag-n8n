#!/bin/bash
set -e

echo "=========================================================="
echo " UTP - Automatizaciones y Low-Code | Configuración RAG Network"
echo "=========================================================="

# 1. Crear la red compartida de Docker si no existe
if ! docker network ls | grep -q "rag-network"; then
  echo "[-] Creando red compartida rag-network..."
  docker network create rag-network
  echo "[✓] Red rag-network creada con éxito."
else
  echo "[✓] La red rag-network ya existe."
fi

# 2. Levantar servicios mediante Docker Compose
echo "[-] Iniciando contenedores (n8n_local, ollama, qdrant)..."
docker compose up -d

# 3. Asegurar que estén conectados a rag-network (en caso de contenedores preexistentes)
echo "[-] Verificando conectividad en rag-network..."
docker network connect rag-network n8n_local 2>/dev/null || true
docker network connect rag-network ollama 2>/dev/null || true
docker network connect rag-network qdrant 2>/dev/null || true

# 4. Descargar modelo ligero en Ollama (llama3.2)
echo "[-] Descargando modelo ligero llama3.2 en Ollama..."
docker exec -i ollama ollama pull llama3.2

echo "=========================================================="
echo " Lista de modelos activos en Ollama:"
docker exec -i ollama ollama list
echo "=========================================================="
echo " [✓] Todo listo:"
echo "     - n8n UI:    http://localhost:5678"
echo "     - Ollama:    http://localhost:11434"
echo "     - Qdrant UI: http://localhost:6333/dashboard"
echo "=========================================================="
