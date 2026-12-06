#!/usr/bin/env bash
set -e

echo "======================================================================"
echo " UTP - Automatizaciones y Low-Code | Despliegue Completo del Stack"
echo "======================================================================"

if ! docker info >/dev/null 2>&1; then
  echo "[!] Docker no está ejecutándose. Abre Docker Desktop e inténtalo de nuevo."
  exit 1
fi

echo "[1/5] Construyendo y levantando los 5 contenedores (n8n, Ollama, Qdrant, PostgreSQL, ML API)..."
docker compose up -d --build

echo "[2/5] Esperando a que PostgreSQL y el microservicio ML estén saludables..."
until docker exec postgres_rag pg_isready -U utp_admin -d rag_database >/dev/null 2>&1; do
  sleep 2
done
until curl -sf http://localhost:8000/health >/dev/null 2>&1; do
  sleep 2
done
echo "      [OK] PostgreSQL y ML API listos."

echo "[3/5] Descargando modelos locales en Ollama (llama3.2 y nomic-embed-text)..."
docker exec ollama ollama pull llama3.2
docker exec ollama ollama pull nomic-embed-text

echo "[4/5] Inicializando tablas en PostgreSQL (rag_database)..."
TABLE_EXISTS=$(docker exec postgres_rag psql -U utp_admin -d rag_database -tAc "SELECT to_regclass('public.estudiantes');")
if [ "$TABLE_EXISTS" != "estudiantes" ]; then
  docker exec -i postgres_rag psql -U utp_admin -d rag_database < seeds/seed_utp_postgres.sql
fi
docker exec -i postgres_rag psql -U utp_admin -d rag_database < ml-desercion/init_alertas_table.sql

echo "[5/5] Sembrando base vectorial Qdrant (si aplica)..."
if command -v python3 >/dev/null 2>&1; then
  python3 seeds/seed_qdrant.py || echo "      [Nota] Puedes ejecutar 'python3 seeds/seed_qdrant.py' manualmente más tarde."
fi

echo ""
echo "======================================================================"
echo " [✓] Entorno desplegado correctamente"
echo "----------------------------------------------------------------------"
echo " - n8n (Editor Web):        http://localhost:5678"
echo " - API ML + SHAP (Swagger): http://localhost:8000/docs"
echo " - Qdrant Dashboard:        http://localhost:6333/dashboard"
echo " - Ollama API:              http://localhost:11434"
echo " - PostgreSQL:              localhost:5432 (db: rag_database, user: utp_admin)"
echo "======================================================================"
