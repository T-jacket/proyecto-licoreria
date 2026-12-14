USE licoreria_db;

-- CONSULTA 1
-- Productos con existencias bajas
SELECT
    id_producto,
    nombre,
    categoria,
    stock_actual,
    stock_minimo
FROM PRODUCTO
WHERE stock_actual <= stock_minimo
ORDER BY stock_actual ASC;

SELECT
    id_producto,
    nombre,
    stock_actual,
    stock_minimo
FROM PRODUCTO
ORDER BY id_producto;

SELECT
    id_producto,
    nombre,
    stock_actual,
    stock_minimo,
    stock_actual - stock_minimo AS diferencia
FROM PRODUCTO
ORDER BY id_producto;

-- CONSULTA 2
-- Pedidos con el nombre del proveedor

SELECT
    P.id_pedido,
    PR.nombre AS proveedor,
    P.fecha_pedido,
    P.estado,
    P.fecha_recepcion,
    P.observaciones
FROM PEDIDO AS P
INNER JOIN PROVEEDOR AS PR
    ON P.id_proveedor = PR.id_proveedor
ORDER BY P.fecha_pedido;

-- CONSULTA 3
-- Costo total de cada pedido

SELECT
    P.id_pedido,
    PR.nombre AS proveedor,
    P.estado,
    SUM(D.cantidad * D.costo_unitario) AS total_pedido
FROM PEDIDO AS P
INNER JOIN PROVEEDOR AS PR
    ON P.id_proveedor = PR.id_proveedor
INNER JOIN DETALLE_PEDIDO AS D
    ON P.id_pedido = D.id_pedido
GROUP BY
    P.id_pedido,
    PR.nombre,
    P.estado
ORDER BY P.id_pedido;

SELECT
    D.id_pedido,
    PR.nombre AS proveedor,
    PRD.nombre AS producto,
    D.cantidad,
    D.costo_unitario,
    D.cantidad * D.costo_unitario AS importe
FROM DETALLE_PEDIDO AS D
INNER JOIN PEDIDO AS P
    ON D.id_pedido = P.id_pedido
INNER JOIN PROVEEDOR AS PR
    ON P.id_proveedor = PR.id_proveedor
INNER JOIN PRODUCTO AS PRD
    ON D.id_producto = PRD.id_producto
WHERE D.id_pedido IN (2, 4)
ORDER BY D.id_pedido, D.id_producto;

-- CONSULTA 4
-- Pedidos pendientes por proveedor

SELECT
    P.id_pedido,
    PR.nombre AS proveedor,
    P.fecha_pedido,
    P.estado,
    P.observaciones
FROM PEDIDO AS P
INNER JOIN PROVEEDOR AS PR
    ON P.id_proveedor = PR.id_proveedor
WHERE P.estado = 'Pendiente'
ORDER BY P.fecha_pedido;

-- CONSULTA 5
-- Cantidad de pedidos por proveedor
SELECT
    PR.id_proveedor,
    PR.nombre AS proveedor,
    COUNT(P.id_pedido) AS total_pedidos
FROM PROVEEDOR AS PR
LEFT JOIN PEDIDO AS P
    ON PR.id_proveedor = P.id_proveedor
GROUP BY
    PR.id_proveedor,
    PR.nombre
ORDER BY total_pedidos DESC;

-- CONSULTA 6
-- Catalogo ordenado por categoria y precio

USE licoreria_db;

SELECT
    id_producto,
    nombre,
    categoria,
    precio_venta,
    stock_actual
FROM PRODUCTO
WHERE activo = TRUE
ORDER BY
    categoria ASC,
    precio_venta DESC;
    
-- CONSULTA 7
-- Valor estimado del inventario a precio de venta

SELECT
    SUM(stock_actual * precio_venta) AS valor_inventario
FROM PRODUCTO
WHERE activo = TRUE;

-- CONSULTA 8
-- Productos que nunca aparecen en pedidos

SELECT
    P.id_producto,
    P.nombre,
    P.categoria,
    P.stock_actual,
    P.precio_venta
FROM PRODUCTO AS P
WHERE NOT EXISTS (
    SELECT 1
    FROM DETALLE_PEDIDO AS D
    WHERE D.id_producto = P.id_producto
)
ORDER BY P.nombre ASC;

-- CONSULTA 9
-- Resumen de actividad por proveedor

SELECT
    PR.id_proveedor,
    PR.nombre AS proveedor,
    COUNT(DISTINCT P.id_pedido) AS total_pedidos,
    COALESCE(
        SUM(D.cantidad * D.costo_unitario),
        0
    ) AS importe_total_pedidos
FROM PROVEEDOR AS PR
LEFT JOIN PEDIDO AS P
    ON PR.id_proveedor = P.id_proveedor
LEFT JOIN DETALLE_PEDIDO AS D
    ON P.id_pedido = D.id_pedido
GROUP BY
    PR.id_proveedor,
    PR.nombre
ORDER BY
    importe_total_pedidos DESC;
    
-- CONSULTA 10
-- Historial de pedidos por periodo

SELECT
    P.id_pedido,
    PR.nombre AS proveedor,
    P.fecha_pedido,
    P.estado,
    COALESCE(
        SUM(D.cantidad * D.costo_unitario),
        0
    ) AS importe_pedido
FROM PEDIDO AS P
INNER JOIN PROVEEDOR AS PR
    ON P.id_proveedor = PR.id_proveedor
LEFT JOIN DETALLE_PEDIDO AS D
    ON P.id_pedido = D.id_pedido
WHERE P.fecha_pedido BETWEEN '2026-10-01' AND '2026-10-31'
GROUP BY
    P.id_pedido,
    PR.nombre,
    P.fecha_pedido,
    P.estado
ORDER BY P.fecha_pedido ASC;
