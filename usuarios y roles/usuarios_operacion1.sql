SELECT
    USER() AS usuario_conectado,
    CURRENT_USER() AS usuario_autenticado,
    CURRENT_ROLE() AS rol_activo;
    
USE licoreria_db;

SELECT
    id_producto,
    nombre,
    precio_venta,
    stock_actual
FROM PRODUCTO;

UPDATE PRODUCTO
SET stock_actual = stock_actual
WHERE id_producto = 1;


USE licoreria_db;

CALL sp_ajustar_inventario(
    6,
    14,
    'Prueba de permiso del usuario operativo'
);


USE licoreria_db;

START TRANSACTION;

-- Registrar una venta de prueba
INSERT INTO VENTA (id_cliente, id_empleado)
VALUES (NULL, 1);

-- Guardar el folio generado
SET @id_venta_prueba = LAST_INSERT_ID();

-- Agregar una unidad de Corona
INSERT INTO DETALLE_VENTA (
    id_venta,
    id_producto,
    cantidad,
    precio_unitario
)
VALUES (
    @id_venta_prueba,
    1,
    1,
    25.00
);

-- Comprobar el inventario dentro de la transacción
SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto = 1;

-- Comprobar el movimiento generado por el trigger
SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_venta = @id_venta_prueba;

ROLLBACK;

-- primera venta ejecutada 

START TRANSACTION;

INSERT INTO VENTA (id_cliente, id_empleado)
VALUES (NULL, 1);

SET @venta_A = LAST_INSERT_ID();

INSERT INTO DETALLE_VENTA (
    id_venta,
    id_producto,
    cantidad,
    precio_unitario
)
VALUES (
    @venta_A,
    1,
    1,
    25.00
);

ROLLBACK 


SELECT
    CONNECTION_ID() AS sesion,
    @@transaction_isolation AS nivel_aislamiento;
    
-- prueba 

USE licoreria_db;

SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;

START TRANSACTION;

SELECT
    precio_venta
FROM PRODUCTO
WHERE id_producto = 1;


ROLLBACK;