-- auditoria 

USE licoreria_db;

-- 1. Inventario de tablas y vistas
SELECT
    TABLE_NAME,
    TABLE_TYPE,
    ENGINE,
    TABLE_ROWS,
    ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024, 2)
        AS espacio_kb
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'licoreria_db'
ORDER BY TABLE_TYPE, TABLE_NAME;

-- 2. Inventario de triggers
SELECT
    TRIGGER_NAME,
    EVENT_MANIPULATION,
    EVENT_OBJECT_TABLE,
    ACTION_TIMING
FROM information_schema.TRIGGERS
WHERE TRIGGER_SCHEMA = 'licoreria_db';

-- 3. Inventario de procedimientos y funciones
SELECT
    ROUTINE_NAME,
    ROUTINE_TYPE,
    DEFINER
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = 'licoreria_db';

-- 4. Inventario de índices
SELECT
    TABLE_NAME,
    INDEX_NAME,
    COLUMN_NAME,
    NON_UNIQUE
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = 'licoreria_db'
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;


-- conteo de registros totales 

USE licoreria_db;

SELECT
    (SELECT COUNT(*) FROM CLIENTE) AS clientes,
    (SELECT COUNT(*) FROM PROVEEDOR) AS proveedores,
    (SELECT COUNT(*) FROM EMPLEADO) AS empleados,
    (SELECT COUNT(*) FROM PRODUCTO) AS productos,
    (SELECT COUNT(*) FROM PEDIDO) AS pedidos,
    (SELECT COUNT(*) FROM DETALLE_PEDIDO) AS detalles_pedido,
    (SELECT COUNT(*) FROM VENTA) AS ventas,
    (SELECT COUNT(*) FROM DETALLE_VENTA) AS detalles_venta,
    (SELECT COUNT(*) FROM MOVIMIENTO_INVENTARIO) AS movimientos;
    
-- rastreo del inventario 

USE licoreria_db;

SELECT
    m.id_movimiento,
    p.nombre AS producto,
    m.tipo_movimiento,
    m.cantidad,
    m.stock_anterior,
    m.stock_nuevo,
    p.stock_actual AS stock_actual_producto,
    m.id_venta,
    m.id_pedido,
    m.fecha_movimiento
FROM MOVIMIENTO_INVENTARIO m
INNER JOIN PRODUCTO p
    ON m.id_producto = p.id_producto
ORDER BY
    m.id_producto,
    m.id_movimiento;
    
-- motivos y referencias 
USE licoreria_db;

SELECT
    id_movimiento,
    id_producto,
    tipo_movimiento,
    cantidad,
    motivo,
    id_venta,
    id_pedido,
    fecha_movimiento
FROM MOVIMIENTO_INVENTARIO
ORDER BY id_movimiento;

-- pedidos y recepciones 

USE licoreria_db;

SELECT
    p.id_pedido,
    p.estado,
    p.fecha_pedido,
    p.fecha_recepcion,
    pr.nombre AS proveedor,
    COUNT(dp.id_producto) AS productos_distintos,
    COALESCE(SUM(dp.cantidad), 0) AS unidades_solicitadas
FROM PEDIDO p
INNER JOIN PROVEEDOR pr
    ON p.id_proveedor = pr.id_proveedor
LEFT JOIN DETALLE_PEDIDO dp
    ON p.id_pedido = dp.id_pedido
GROUP BY
    p.id_pedido,
    p.estado,
    p.fecha_pedido,
    p.fecha_recepcion,
    pr.nombre
ORDER BY p.id_pedido;

-- productos y existencias 

USE licoreria_db;

SELECT
    id_producto,
    nombre,
    categoria,
    precio_venta,
    stock_actual,
    stock_minimo,
    activo,
    CASE
        WHEN activo = 0 THEN 'INACTIVO'
        WHEN stock_actual = 0 THEN 'SIN EXISTENCIAS'
        WHEN stock_actual <= stock_minimo THEN 'REPOSICION NECESARIA'
        ELSE 'STOCK SUFICIENTE'
    END AS estado_inventario
FROM PRODUCTO
ORDER BY id_producto;

-- tickets 
USE licoreria_db;

SELECT
    v.id_venta,
    v.fecha_venta,
    COALESCE(c.nombre, 'Venta anónima') AS cliente,
    e.nombre AS empleado,
    COUNT(dv.id_producto) AS productos_distintos,
    COALESCE(SUM(dv.cantidad), 0) AS unidades,
    COALESCE(
        SUM(dv.cantidad * dv.precio_unitario),
        0
    ) AS total_venta
FROM VENTA v
LEFT JOIN CLIENTE c
    ON v.id_cliente = c.id_cliente
INNER JOIN EMPLEADO e
    ON v.id_empleado = e.id_empleado
LEFT JOIN DETALLE_VENTA dv
    ON v.id_venta = dv.id_venta
GROUP BY
    v.id_venta,
    v.fecha_venta,
    c.nombre,
    e.nombre
ORDER BY v.id_venta;

-- integridad de los importes 
USE licoreria_db;

SELECT
    dv.id_venta,
    dv.id_producto,
    p.nombre AS producto,
    dv.cantidad,
    dv.precio_unitario,
    (dv.cantidad * dv.precio_unitario) AS subtotal,
    CASE
        WHEN dv.cantidad <= 0 THEN 'CANTIDAD INVALIDA'
        WHEN dv.precio_unitario < 0 THEN 'PRECIO INVALIDO'
        ELSE 'CORRECTO'
    END AS validacion
FROM DETALLE_VENTA dv
INNER JOIN PRODUCTO p
    ON dv.id_producto = p.id_producto
ORDER BY dv.id_venta, dv.id_producto;

-- integridad referencial 

USE licoreria_db;

SELECT
    'VENTA SIN EMPLEADO' AS problema,
    COUNT(*) AS registros
FROM VENTA v
LEFT JOIN EMPLEADO e
    ON v.id_empleado = e.id_empleado
WHERE e.id_empleado IS NULL

UNION ALL

SELECT
    'VENTA CON CLIENTE INEXISTENTE',
    COUNT(*)
FROM VENTA v
LEFT JOIN CLIENTE c
    ON v.id_cliente = c.id_cliente
WHERE v.id_cliente IS NOT NULL
  AND c.id_cliente IS NULL

UNION ALL

SELECT
    'DETALLE SIN VENTA',
    COUNT(*)
FROM DETALLE_VENTA dv
LEFT JOIN VENTA v
    ON dv.id_venta = v.id_venta
WHERE v.id_venta IS NULL

UNION ALL

SELECT
    'DETALLE SIN PRODUCTO',
    COUNT(*)
FROM DETALLE_VENTA dv
LEFT JOIN PRODUCTO p
    ON dv.id_producto = p.id_producto
WHERE p.id_producto IS NULL;

-- seguridad y permisos 
SHOW GRANTS FOR 'rol_operativo_licoreria';

SHOW GRANTS FOR 'usuario_licoreria'@'localhost';

USE licoreria_db;

SELECT
    @@autocommit AS autocommit,
    @@transaction_isolation AS aislamiento;

SELECT
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto IN (1, 6, 7)
ORDER BY id_producto;

USE licoreria_db;

SELECT
    p.id_producto,
    p.nombre,
    p.stock_actual,
    m.stock_nuevo AS ultimo_stock_registrado,
    m.id_movimiento AS ultimo_movimiento,
    CASE
        WHEN p.stock_actual = m.stock_nuevo
            THEN 'COINCIDE'
        ELSE 'DIFERENCIA'
    END AS resultado
FROM PRODUCTO p
LEFT JOIN MOVIMIENTO_INVENTARIO m
    ON m.id_movimiento = (
        SELECT MAX(m2.id_movimiento)
        FROM MOVIMIENTO_INVENTARIO m2
        WHERE m2.id_producto = p.id_producto
    )
ORDER BY p.id_producto;


USE licoreria_db;

SHOW CREATE TRIGGER trg_validar_detalle_venta;


USE licoreria_db;

SELECT
    TRIGGER_NAME,
    ACTION_TIMING,
    EVENT_MANIPULATION,
    EVENT_OBJECT_TABLE,
    ACTION_STATEMENT
FROM information_schema.TRIGGERS
WHERE TRIGGER_SCHEMA = 'licoreria_db'
  AND TRIGGER_NAME = 'trg_validar_detalle_venta';
  

USE licoreria_db;

SELECT
    TRIGGER_NAME,
    ACTION_TIMING,
    EVENT_MANIPULATION,
    EVENT_OBJECT_TABLE,
    ACTION_STATEMENT
FROM information_schema.TRIGGERS
WHERE TRIGGER_SCHEMA = 'licoreria_db'
  AND TRIGGER_NAME = 'trg_descontar_stock_venta';
  
USE licoreria_db;

SELECT
    ROUTINE_NAME,
    ROUTINE_TYPE,
    ROUTINE_DEFINITION
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = 'licoreria_db'
  AND ROUTINE_NAME = 'sp_recibir_pedido';
  
USE licoreria_db;

SELECT
    ROUTINE_NAME,
    ROUTINE_TYPE,
    ROUTINE_DEFINITION
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = 'licoreria_db'
  AND ROUTINE_NAME = 'sp_ajustar_inventario';
  
  
USE licoreria_db;

SELECT
    TABLE_NAME,
    INDEX_NAME,
    COLUMN_NAME,
    NON_UNIQUE,
    SEQ_IN_INDEX
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = 'licoreria_db'
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;


USE licoreria_db;

EXPLAIN
SELECT *
FROM PRODUCTO
WHERE id_producto = 1;

EXPLAIN
SELECT *
FROM DETALLE_VENTA
WHERE id_venta = 13;

EXPLAIN
SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_producto = 6;


EXPLAIN
SELECT *
FROM PRODUCTO
WHERE id_producto = 1;

EXPLAIN
SELECT *
FROM DETALLE_VENTA
WHERE id_venta = 13;

EXPLAIN
SELECT *
FROM PRODUCTO
WHERE id_producto = 1;

USE licoreria_db;

EXPLAIN
SELECT *
FROM VENTA
WHERE fecha_venta >= '2026-11-22';

EXPLAIN
SELECT *
FROM PEDIDO
WHERE fecha_pedido >= '2026-10-10';

EXPLAIN
SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE fecha_movimiento >= '2026-12-01';

EXPLAIN
SELECT *
FROM VENTA
WHERE fecha_venta >= '2026-11-22';

USE licoreria_db;

EXPLAIN
SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_producto = 6
  AND tipo_movimiento = 'ENTRADA';
  
DESCRIBE VENTA;

DESCRIBE DETALLE_VENTA;


SELECT id_empleado, nombre
FROM EMPLEADO
ORDER BY id_empleado;

SELECT id_cliente, nombre
FROM CLIENTE
ORDER BY id_cliente;

-- 1. Comprobar existencias de Corona
SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto = 1;


-- 2. Comprobar que la venta 25 no existe
SELECT *
FROM VENTA
WHERE id_venta = 25;


-- 3. Comprobar que no quedó el detalle
SELECT *
FROM DETALLE_VENTA
WHERE id_venta = 25;


-- 4. Comprobar que no quedó el movimiento
SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_venta = 25;

SELECT id_producto, nombre, stock_actual
FROM PRODUCTO
WHERE id_producto = 1;

SELECT *
FROM VENTA
WHERE id_venta >= 26;

SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_venta >= 26;

-- Consultar pedidos pendientes
SELECT *
FROM PEDIDO
WHERE estado = 'Pendiente';

-- Consultar los detalles de los pedidos
SELECT *
FROM DETALLE_PEDIDO
ORDER BY id_pedido;

DESCRIBE DETALLE_PEDIDO;

-- 1. Verificar el estado del pedido
SELECT id_pedido, estado
FROM PEDIDO
WHERE id_pedido = 4;

-- 2. Verificar el inventario actualizado
SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto IN (2, 8);

-- 3. Verificar los movimientos de entrada
SELECT
    id_movimiento,
    id_producto,
    tipo_movimiento,
    cantidad,
    stock_anterior,
    stock_nuevo,
    motivo
FROM MOVIMIENTO_INVENTARIO
WHERE id_pedido = 4;

DESCRIBE CLIENTE;


DESCRIBE EMPLEADO;

DESCRIBE vista_tickets;
DESCRIBE vista_inventario;
DESCRIBE vista_resumen_ventas;


USE licoreria_db;

SELECT
    TABLE_NAME AS Tabla,
    COLUMN_NAME AS Campo,
    COLUMN_TYPE AS `Tipo de dato`,
    IS_NULLABLE AS `Permite NULL`,
    COLUMN_KEY AS `Clave`,
    COLUMN_DEFAULT AS `Valor predeterminado`,
    EXTRA AS `Extra`
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'licoreria_db'
ORDER BY TABLE_NAME, ORDINAL_POSITION;



SELECT
    TABLE_NAME AS Tabla,
    COLUMN_NAME AS Campo,
    CONSTRAINT_NAME AS Restriccion,
    REFERENCED_TABLE_NAME AS Tabla_referenciada,
    REFERENCED_COLUMN_NAME AS Campo_referenciado
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'licoreria_db'
  AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME;


GRANT INSERT, UPDATE
ON licoreria_db.empleado
TO 'rol_operativo_licoreria'@'%';

GRANT INSERT, UPDATE
ON licoreria_db.empleado
TO 'rol_operativo_licoreria'@'%';