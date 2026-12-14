
USE licoreria_db;

-- Clientes que aceptan registrarse
CREATE TABLE IF NOT EXISTS CLIENTE (
    id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(20) NULL,
    correo VARCHAR(100) NULL,
    fecha_registro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

-- Empleados que pueden registrar ventas
CREATE TABLE IF NOT EXISTS EMPLEADO (
    id_empleado INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

SHOW TABLES;

DESCRIBE CLIENTE;

DESCRIBE EMPLEADO;


SHOW TABLES;

DESCRIBE CLIENTE;

-- CREAR LA TABLA VENTA

CREATE TABLE IF NOT EXISTS VENTA (
    id_venta INT AUTO_INCREMENT PRIMARY KEY,
    fecha_venta DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_cliente INT NULL,
    id_empleado INT NOT NULL,

    CONSTRAINT fk_venta_cliente
        FOREIGN KEY (id_cliente)
        REFERENCES CLIENTE(id_cliente),

    CONSTRAINT fk_venta_empleado
        FOREIGN KEY (id_empleado)
        REFERENCES EMPLEADO(id_empleado)
);

DESCRIBE VENTA;

SHOW CREATE TABLE VENTA;

-- PASO 4: CREAR LA TABLA DETALLE_VENTA

CREATE TABLE IF NOT EXISTS DETALLE_VENTA (
    id_venta INT NOT NULL,
    id_producto INT NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,

    PRIMARY KEY (id_venta, id_producto),

    CONSTRAINT fk_detalle_venta_venta
        FOREIGN KEY (id_venta)
        REFERENCES VENTA(id_venta),

    CONSTRAINT fk_detalle_venta_producto
        FOREIGN KEY (id_producto)
        REFERENCES PRODUCTO(id_producto),

    CONSTRAINT chk_detalle_venta_cantidad
        CHECK (cantidad > 0),

    CONSTRAINT chk_detalle_venta_precio
        CHECK (precio_unitario >= 0)
);


DESCRIBE DETALLE_VENTA;

-- PASO 5: VERIFICAR LAS RELACIONES Y RESTRICCIONES

SHOW CREATE TABLE VENTA;

SHOW CREATE TABLE DETALLE_VENTA;

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    CONSTRAINT_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'licoreria_db'
  AND TABLE_NAME IN ('VENTA', 'DETALLE_VENTA')
  AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, CONSTRAINT_NAME;

-- INSERTAR EMPLEADOS DE PRUEBA

INSERT INTO EMPLEADO (nombre)
VALUES
    ('Carlos Mendoza'),
    ('Ana Ramirez'),
    ('Luis Herrera');


SELECT id_empleado, nombre, activo
FROM EMPLEADO
ORDER BY id_empleado;


-- PASO 7: INSERTAR CLIENTES DE PRUEBA

INSERT INTO CLIENTE (nombre, telefono, correo)
VALUES
    ('Andrea Torres', '2294567810', 'andrea@example.com'),
    ('Miguel Santos', '2295678120', 'miguel@example.com'),
    ('Fernanda Cruz', NULL, NULL);

-- PASO 8: VERIFICAR CLIENTES Y EMPLEADOS

SELECT id_cliente, nombre, telefono, correo, activo
FROM CLIENTE
ORDER BY id_cliente;

SELECT id_empleado, nombre, activo
FROM EMPLEADO
ORDER BY id_empleado;

-- VERIFICAR SI YA EXISTEN VENTAS Y DETALLES

SELECT COUNT(*) AS total_ventas
FROM VENTA;

SELECT COUNT(*) AS total_detalles
FROM DETALLE_VENTA;

-- PASO 9: REGISTRAR VENTAS DE PRUEBA

-- VENTA 2: MIGUEL SANTOS
INSERT INTO VENTA (id_cliente, id_empleado)
VALUES (2, 2);

-- VENTA 3: VENTA ANÓNIMA
INSERT INTO VENTA (id_cliente, id_empleado)
VALUES (NULL, 3);

-- VENTA 4: FERNANDA CRUZ
INSERT INTO VENTA (id_cliente, id_empleado)
VALUES (3, 1);

-- VERIFICAR LAS VENTAS REGISTRADAS

SELECT
    v.id_venta,
    v.fecha_venta,
    c.nombre AS cliente,
    e.nombre AS empleado
FROM VENTA v
LEFT JOIN CLIENTE c
    ON v.id_cliente = c.id_cliente
INNER JOIN EMPLEADO e
    ON v.id_empleado = e.id_empleado
ORDER BY v.id_venta;

-- PASO 10: CONSULTAR PRODUCTOS PARA REGISTRAR LAS VENTAS
SELECT
    id_producto,
    nombre,
    precio_venta,
    stock_actual
FROM PRODUCTO
ORDER BY id_producto;

-- PASO 11: REGISTRAR PRODUCTOS EN CADA VENTA

INSERT INTO DETALLE_VENTA
    (id_venta, id_producto, cantidad, precio_unitario)
VALUES

-- VENTA 13: ANDREA TORRES
(13, 1, 2, 25.00),
(13, 2, 1, 28.00),
(13, 3, 1, 239.00),

-- VENTA 14: MIGUEL SANTOS
(14, 4, 1, 189.00),
(14, 5, 1, 249.00),

-- VENTA 15: VENTA ANÓNIMA
(15, 1, 3, 25.00),
(15, 6, 1, 225.00),

-- VENTA 16: FERNANDA CRUZ
(16, 7, 1, 279.00),
(16, 8, 2, 159.00);

-- PASO 12: CONSULTAR DETALLES DE LAS VENTAS

SELECT
    id_venta,
    id_producto,
    cantidad,
    precio_unitario,
    cantidad * precio_unitario AS subtotal
FROM DETALLE_VENTA
ORDER BY id_venta, id_producto;

-- PASO 13: CALCULAR EL TOTAL DE CADA VENTA

SELECT
    id_venta,
    SUM(cantidad * precio_unitario) AS total_venta
FROM DETALLE_VENTA
GROUP BY id_venta
ORDER BY id_venta;

-- PASO 14: GENERAR TICKET DETALLADO DE VENTA

SELECT
    v.id_venta AS folio,
    v.fecha_venta,
    COALESCE(c.nombre, 'Cliente no registrado') AS cliente,
    e.nombre AS empleado,
    p.nombre AS producto,
    dv.cantidad,
    dv.precio_unitario,
    (dv.cantidad * dv.precio_unitario) AS subtotal,
    SUM(dv.cantidad * dv.precio_unitario)
        OVER (PARTITION BY v.id_venta) AS total_venta

FROM VENTA v

LEFT JOIN CLIENTE c
    ON v.id_cliente = c.id_cliente

INNER JOIN EMPLEADO e
    ON v.id_empleado = e.id_empleado

INNER JOIN DETALLE_VENTA dv
    ON v.id_venta = dv.id_venta

INNER JOIN PRODUCTO p
    ON dv.id_producto = p.id_producto

ORDER BY v.id_venta, p.nombre;

-- PASO 15: RESUMEN GENERAL DE VENTAS

SELECT
    v.id_venta AS folio,
    v.fecha_venta,
    COALESCE(c.nombre, 'Venta anónima') AS cliente,
    e.nombre AS empleado,
    COUNT(dv.id_producto) AS productos_distintos,
    SUM(dv.cantidad) AS unidades_vendidas,
    SUM(dv.cantidad * dv.precio_unitario) AS total_venta

FROM VENTA v

LEFT JOIN CLIENTE c
    ON v.id_cliente = c.id_cliente

INNER JOIN EMPLEADO e
    ON v.id_empleado = e.id_empleado

INNER JOIN DETALLE_VENTA dv
    ON v.id_venta = dv.id_venta

GROUP BY
    v.id_venta,
    v.fecha_venta,
    c.nombre,
    e.nombre

ORDER BY v.id_venta;


-- CONSULTA 16: VENTAS REALIZADAS POR EMPLEADO

SELECT
    e.id_empleado,
    e.nombre AS empleado,
    COUNT(DISTINCT v.id_venta) AS ventas_realizadas,
    SUM(dv.cantidad) AS unidades_vendidas,
    SUM(dv.cantidad * dv.precio_unitario) AS total_vendido
FROM EMPLEADO e
LEFT JOIN VENTA v
    ON e.id_empleado = v.id_empleado
LEFT JOIN DETALLE_VENTA dv
    ON v.id_venta = dv.id_venta
GROUP BY
    e.id_empleado,
    e.nombre
ORDER BY total_vendido DESC;


-- CONSULTA 17: CLIENTES CON MAYOR VOLUMEN DE COMPRAS

SELECT
    c.id_cliente,
    c.nombre AS cliente,
    COUNT(DISTINCT v.id_venta) AS compras_realizadas,
    SUM(dv.cantidad) AS unidades_compradas,
    SUM(dv.cantidad * dv.precio_unitario) AS gasto_total
FROM CLIENTE c
INNER JOIN VENTA v
    ON c.id_cliente = v.id_cliente
INNER JOIN DETALLE_VENTA dv
    ON v.id_venta = dv.id_venta
GROUP BY
    c.id_cliente,
    c.nombre
ORDER BY gasto_total DESC;


-- CONSULTA 18: MOVIMIENTO DE PRODUCTOS

SELECT
    p.id_producto,
    p.nombre AS producto,
    p.categoria,
    COALESCE(SUM(dv.cantidad), 0) AS unidades_vendidas,
    COALESCE(
        SUM(dv.cantidad * dv.precio_unitario), 0
    ) AS ingreso_generado
FROM PRODUCTO p
LEFT JOIN DETALLE_VENTA dv
    ON p.id_producto = dv.id_producto
GROUP BY
    p.id_producto,
    p.nombre,
    p.categoria
ORDER BY unidades_vendidas DESC, ingreso_generado DESC;


-- CONSULTA 19: GANANCIA ESTIMADA POR PRODUCTO

SELECT
    p.id_producto,
    p.nombre AS producto,
    p.precio_venta,
    ROUND(
        SUM(dp.cantidad * dp.costo_unitario)
        / NULLIF(SUM(dp.cantidad), 0), 2
    ) AS costo_promedio,
    ROUND(
        p.precio_venta -
        (
            SUM(dp.cantidad * dp.costo_unitario)
            / NULLIF(SUM(dp.cantidad), 0)
        ), 2
    ) AS ganancia_estimada
FROM PRODUCTO p
INNER JOIN DETALLE_PEDIDO dp
    ON p.id_producto = dp.id_producto
INNER JOIN PEDIDO pe
    ON dp.id_pedido = pe.id_pedido
WHERE pe.estado = 'Recibido'
GROUP BY
    p.id_producto,
    p.nombre,
    p.precio_venta
ORDER BY ganancia_estimada DESC;


-- CONSULTA 20: ANALISIS INTEGRAL DE PRODUCTOS Y VENTAS

SELECT
    p.id_producto,
    p.nombre AS producto,
    p.stock_actual,
    p.precio_venta,

    COALESCE(v.unidades_vendidas, 0)
        AS unidades_vendidas,

    COALESCE(v.ingreso_generado, 0)
        AS ingreso_generado,

    ROUND(COALESCE(c.costo_promedio, 0), 2)
        AS costo_promedio,

    ROUND(
        p.precio_venta - COALESCE(c.costo_promedio, 0), 2
    ) AS ganancia_estimada

FROM PRODUCTO p

LEFT JOIN (
    SELECT
        id_producto,
        SUM(cantidad) AS unidades_vendidas,
        SUM(cantidad * precio_unitario) AS ingreso_generado
    FROM DETALLE_VENTA
    GROUP BY id_producto
) v
    ON p.id_producto = v.id_producto

LEFT JOIN (
    SELECT
        dp.id_producto,
        SUM(dp.cantidad * dp.costo_unitario)
            / NULLIF(SUM(dp.cantidad), 0) AS costo_promedio
    FROM DETALLE_PEDIDO dp
    INNER JOIN PEDIDO pe
        ON dp.id_pedido = pe.id_pedido
    WHERE pe.estado = 'Recibido'
    GROUP BY dp.id_producto
) c
    ON p.id_producto = c.id_producto

ORDER BY ingreso_generado DESC;
