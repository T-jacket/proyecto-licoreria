USE licoreria_db;

DESCRIBE empleado;

ALTER TABLE empleado
ADD COLUMN telefono VARCHAR(20) NULL,
ADD COLUMN correo VARCHAR(100) NULL,
ADD COLUMN puesto VARCHAR(50) NOT NULL DEFAULT 'Empleado',
ADD COLUMN fecha_contratacion DATE NULL;