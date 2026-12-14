
USE licoreria_db;

-- REGISTRO DEL INVENTARIO INICIAL

INSERT INTO MOVIMIENTO_INVENTARIO (
    id_producto,
    tipo_movimiento,
    cantidad,
    stock_anterior,
    stock_nuevo,
    motivo
)
SELECT
    p.id_producto,
    'AJUSTE',
    p.stock_actual,
    0,
    p.stock_actual,
    'Inventario inicial del sistema'
FROM PRODUCTO p
WHERE NOT EXISTS (
    SELECT 1
    FROM MOVIMIENTO_INVENTARIO m
    WHERE m.id_producto = p.id_producto
      AND m.tipo_movimiento = 'AJUSTE'
      AND m.motivo = 'Inventario inicial del sistema'
      AND m.id_venta IS NULL
      AND m.id_pedido IS NULL
);

-- comprobacion de resultados 

SELECT
    m.id_movimiento,
    p.nombre,
    m.tipo_movimiento,
    m.cantidad,
    m.stock_anterior,
    m.stock_nuevo,
    m.motivo
FROM MOVIMIENTO_INVENTARIO m
INNER JOIN PRODUCTO p
    ON m.id_producto = p.id_producto
ORDER BY m.id_movimiento;
