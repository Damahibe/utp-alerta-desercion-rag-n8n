-- Script de inicialización de Base de Datos UTP para RAG SQL
-- Base de datos: rag_database

CREATE EXTENSION IF NOT EXISTS vector;

-- Eliminar tablas previas si existen
DROP TABLE IF EXISTS matriculas CASCADE;
DROP TABLE IF EXISTS asignaturas CASCADE;
DROP TABLE IF EXISTS estudiantes CASCADE;
DROP TABLE IF EXISTS carreras CASCADE;
DROP TABLE IF EXISTS documentos_institucionales CASCADE;

-- 1. Tabla de Carreras / Programas Académicos
CREATE TABLE carreras (
    id SERIAL PRIMARY KEY,
    codigo_carrera VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    facultad VARCHAR(100) NOT NULL,
    duracion_semestres INT DEFAULT 10,
    costo_base NUMERIC(10,2) DEFAULT 1200000.00
);

-- 2. Tabla de Estudiantes
CREATE TABLE estudiantes (
    id SERIAL PRIMARY KEY,
    codigo_estudiantil VARCHAR(20) UNIQUE NOT NULL,
    nombre_completo VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    carrera_id INT NOT NULL REFERENCES carreras(id) ON DELETE RESTRICT,
    semestre_actual INT NOT NULL CHECK (semestre_actual BETWEEN 1 AND 12),
    promedio_acumulado NUMERIC(3,2) NOT NULL CHECK (promedio_acumulado BETWEEN 0.0 AND 5.0),
    estado_academico VARCHAR(30) NOT NULL DEFAULT 'Activo', -- 'Activo', 'Prueba Académica', 'Graduado'
    tiene_beca BOOLEAN NOT NULL DEFAULT FALSE,
    tipo_beca VARCHAR(50) DEFAULT 'Ninguna', -- 'Beca Excelencia', 'Beca Deportiva', 'Subsidio Alimentario', 'Ninguna'
    ciudad_origen VARCHAR(80) NOT NULL,
    fecha_ingreso DATE NOT NULL
);

-- 3. Tabla de Asignaturas
CREATE TABLE asignaturas (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    creditos INT NOT NULL CHECK (creditos BETWEEN 1 AND 10),
    departamento VARCHAR(100) NOT NULL
);

-- 4. Tabla de Matrículas y Calificaciones
CREATE TABLE matriculas (
    id SERIAL PRIMARY KEY,
    estudiante_id INT NOT NULL REFERENCES estudiantes(id) ON DELETE CASCADE,
    asignatura_id INT NOT NULL REFERENCES asignaturas(id) ON DELETE RESTRICT,
    periodo VARCHAR(10) NOT NULL, -- Ej: '2024-1', '2024-2'
    nota_definitiva NUMERIC(3,2) NOT NULL CHECK (nota_definitiva BETWEEN 0.0 AND 5.0),
    estado_materia VARCHAR(20) NOT NULL -- 'Aprobada', 'Reprobada'
);

-- 5. Tabla Vectorial para RAG Híbrido (Documentos con PGVector)
CREATE TABLE documentos_institucionales (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(200) NOT NULL,
    categoria VARCHAR(100) NOT NULL,
    contenido TEXT NOT NULL,
    embedding VECTOR(768)
);

-- Población de datos de Carreras
INSERT INTO carreras (codigo_carrera, nombre, facultad, duracion_semestres, costo_base) VALUES
('ISC-01', 'Ingeniería de Sistemas y Computación', 'Facultad de Ingenierías', 10, 1450000.00),
('IND-02', 'Ingeniería Industrial', 'Facultad de Ingenierías', 10, 1400000.00),
('MEC-03', 'Ingeniería Mecánica', 'Facultad de Ingenierías', 10, 1380000.00),
('MED-04', 'Medicina', 'Facultad de Ciencias de la Salud', 12, 2800000.00),
('AMB-05', 'Administración del Medio Ambiente', 'Facultad de Ciencias Ambientales', 10, 1250000.00);

-- Población de datos de Asignaturas
INSERT INTO asignaturas (codigo, nombre, creditos, departamento) VALUES
('IS701', 'Inteligencia Artificial y Machine Learning', 4, 'Sistemas'),
('IS502', 'Bases de Datos Relacionales y NoSQL', 3, 'Sistemas'),
('IS303', 'Estructuras de Datos y Algoritmos', 4, 'Sistemas'),
('CB101', 'Cálculo Diferencial', 4, 'Ciencias Básicas'),
('CB202', 'Álgebra Lineal', 3, 'Ciencias Básicas'),
('IN401', 'Gestión de Operaciones', 3, 'Industrial'),
('MD301', 'Fisiología Humana', 5, 'Medicina');

-- Población de datos de Estudiantes
INSERT INTO estudiantes (codigo_estudiantil, nombre_completo, email, carrera_id, semestre_actual, promedio_acumulado, estado_academico, tiene_beca, tipo_beca, ciudad_origen, fecha_ingreso) VALUES
('108801', 'Daniel Hincapié', 'danielhincapie25@gmail.com', 1, 8, 4.65, 'Activo', TRUE, 'Beca Excelencia', 'Pereira', '2021-02-01'),
('108802', 'Valentina Morales', 'valentina.morales@utp.edu.co', 1, 8, 4.45, 'Activo', TRUE, 'Beca Excelencia', 'Dosquebradas', '2021-02-01'),
('108803', 'Mateo Ramírez', 'mateo.ramirez@utp.edu.co', 1, 6, 3.80, 'Activo', FALSE, 'Ninguna', 'Manizales', '2022-02-01'),
('108804', 'Camila Gómez', 'camila.gomez@utp.edu.co', 1, 4, 2.85, 'Prueba Académica', FALSE, 'Ninguna', 'Pereira', '2023-02-01'),
('108805', 'Alejandro Restrepo', 'alejandro.restrepo@utp.edu.co', 1, 9, 4.80, 'Activo', TRUE, 'Beca Excelencia', 'Armenia', '2020-08-01'),

('108806', 'Sofía Ospina', 'sofia.ospina@utp.edu.co', 2, 7, 4.30, 'Activo', TRUE, 'Beca Deportiva', 'Pereira', '2021-08-01'),
('108807', 'Andrés Castro', 'andres.castro@utp.edu.co', 2, 5, 3.40, 'Activo', FALSE, 'Ninguna', 'Santa Rosa', '2022-08-01'),
('108808', 'Mariana Duque', 'mariana.duque@utp.edu.co', 2, 8, 4.10, 'Activo', FALSE, 'Ninguna', 'Dosquebradas', '2021-02-01'),

('108809', 'Juan Pablo Marín', 'juan.marin@utp.edu.co', 3, 9, 3.90, 'Activo', FALSE, 'Ninguna', 'Cartago', '2020-08-01'),
('108810', 'Santiago Vargas', 'santiago.vargas@utp.edu.co', 3, 3, 2.70, 'Prueba Académica', FALSE, 'Ninguna', 'Pereira', '2023-08-01'),

('108811', 'Laura Henao', 'laura.henao@utp.edu.co', 4, 10, 4.75, 'Activo', TRUE, 'Beca Excelencia', 'Pereira', '2020-02-01'),
('108812', 'Felipe Salazar', 'felipe.salazar@utp.edu.co', 4, 8, 4.20, 'Activo', FALSE, 'Ninguna', 'Manizales', '2021-02-01'),
('108813', 'Carolina Torres', 'carolina.torres@utp.edu.co', 4, 4, 3.60, 'Activo', FALSE, 'Ninguna', 'Armenia', '2023-02-01'),

('108814', 'Esteban Ríos', 'esteban.rios@utp.edu.co', 5, 6, 4.25, 'Activo', TRUE, 'Subsidio Alimentario', 'Pereira', '2022-02-01'),
('108815', 'Juliana Cardona', 'juliana.cardona@utp.edu.co', 5, 5, 3.75, 'Activo', FALSE, 'Ninguna', 'Dosquebradas', '2022-08-01');

-- Población de Matrículas y Calificaciones
INSERT INTO matriculas (estudiante_id, asignatura_id, periodo, nota_definitiva, estado_materia) VALUES
(1, 1, '2024-1', 4.8, 'Aprobada'),
(1, 2, '2024-1', 4.7, 'Aprobada'),
(1, 3, '2023-2', 4.5, 'Aprobada'),
(2, 1, '2024-1', 4.4, 'Aprobada'),
(2, 2, '2024-1', 4.5, 'Aprobada'),
(3, 2, '2024-1', 3.6, 'Aprobada'),
(3, 4, '2023-1', 3.2, 'Aprobada'),
(4, 4, '2024-1', 2.3, 'Reprobada'),
(4, 5, '2024-1', 2.8, 'Reprobada'),
(5, 1, '2024-1', 5.0, 'Aprobada'),
(5, 2, '2024-1', 4.9, 'Aprobada'),
(6, 6, '2024-1', 4.5, 'Aprobada'),
(7, 6, '2024-1', 3.5, 'Aprobada'),
(10, 4, '2024-1', 2.4, 'Reprobada'),
(11, 7, '2024-1', 4.9, 'Aprobada'),
(12, 7, '2024-1', 4.1, 'Aprobada');
