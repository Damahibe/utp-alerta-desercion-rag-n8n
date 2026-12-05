CREATE TABLE IF NOT EXISTS alertas_desercion (
    id SERIAL PRIMARY KEY,
    codigo_estudiantil VARCHAR(40) NOT NULL,
    nombre_completo VARCHAR(150) NOT NULL,
    carrera VARCHAR(150),
    email VARCHAR(150),
    modelo_usado VARCHAR(60) NOT NULL,
    clase_predicha VARCHAR(30) NOT NULL,
    probabilidad_desercion NUMERIC(5, 4) NOT NULL,
    nivel_riesgo VARCHAR(20) NOT NULL,
    requiere_alerta BOOLEAN NOT NULL DEFAULT FALSE,
    resumen_shap TEXT,
    plan_intervencion_ia TEXT,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
