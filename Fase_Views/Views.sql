-- FASE: CREACION DE VISTAS
-- Base de datos: licoreria_db

USE licoreria_db;


-- VIEW 1: TICKETS DE VENTA

CREATE OR REPLACE VIEW vista_tickets AS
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
    ON dv.id_producto = p.id_producto;

-- COMPROBACION DE LA VIEW 1

SELECT *
FROM vista_tickets
ORDER BY folio, producto;

SHOW FULL TABLES
WHERE Table_type = 'VIEW';


-- VIEW 2: INVENTARIO DE PRODUCTOS

CREATE OR REPLACE VIEW vista_inventario AS
SELECT
    id_producto,
    nombre AS producto,
    categoria,
    precio_venta,
    stock_actual,
    stock_minimo,

    CASE
        WHEN activo = FALSE THEN 'Inactivo'
        WHEN stock_actual = 0 THEN 'Sin existencias'
        WHEN stock_actual <= stock_minimo THEN 'Stock bajo'
        ELSE 'Disponible'
    END AS estado_inventario

FROM PRODUCTO;

-- COMPROBACION DE LA VIEW 2

SELECT *
FROM vista_inventario
ORDER BY id_producto;

SHOW FULL TABLES
WHERE Table_type = 'VIEW';


-- VIEW 3: RESUMEN GENERAL DE VENTAS

CREATE OR REPLACE VIEW vista_resumen_ventas AS
SELECT
    v.id_venta AS folio,
    v.fecha_venta,
    COALESCE(c.nombre, 'Venta anónima') AS cliente,
    e.nombre AS empleado,

    COUNT(dv.id_producto) AS productos_distintos,

    SUM(dv.cantidad) AS unidades_vendidas,

    SUM(dv.cantidad * dv.precio_unitario)
        AS total_venta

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
    e.nombre;

-- COMPROBACION DE LA VIEW 3

SELECT *
FROM vista_resumen_ventas
ORDER BY folio;

-- VERIFICACION FINAL DE LAS VISTAS

SHOW FULL TABLES
WHERE Table_type = 'VIEW';

