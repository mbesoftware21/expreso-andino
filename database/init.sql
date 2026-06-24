-- Create Tables
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'Operario'
);



-- Seed Data
INSERT INTO users (email, password, full_name, role) 
VALUES 
('admin@andino.com', 'test123', 'Juan Pérez', 'Admin'),
('operario@andino.com', 'test123', 'Laura Sánchez', 'Operario');

CREATE TABLE IF NOT EXISTS shipments (
    id SERIAL PRIMARY KEY,
    tracking_number VARCHAR(100) UNIQUE NOT NULL,
    origin VARCHAR(255) NOT NULL,
    destination VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed Data para Envíos de prueba (Demostrar ciclo de vida)
INSERT INTO shipments (tracking_number, origin, destination, status)
VALUES 
('ANDINO-1001', 'Bogotá', 'Medellín', 'PENDING'),
('ANDINO-1002', 'Cali', 'Barranquilla', 'IN_TRANSIT'),
('ANDINO-1003', 'Bucaramanga', 'Cartagena', 'DELIVERED');

