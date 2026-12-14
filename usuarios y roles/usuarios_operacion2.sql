-- intento de segunda venta 

START TRANSACTION;

INSERT INTO VENTA (id_cliente, id_empleado)
VALUES (NULL, 1);

SET @venta_B = LAST_INSERT_ID();

INSERT INTO DETALLE_VENTA (
    id_venta,
    id_producto,
    cantidad,
    precio_unitario
)
VALUES (
    @venta_B,
    1,
    36,
    25.00
);


SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto = 1;

SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_venta = @venta_B;

ROLLBACK 

SELECT
    CONNECTION_ID() AS sesion,
    @@transaction_isolation AS nivel_aislamiento;
    
    
    
USE licoreria_db;

SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;

START TRANSACTION;

UPDATE PRODUCTO
SET precio_venta = 26.00
WHERE id_producto = 1;

COMMIT;