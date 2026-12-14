SELECT
    CONNECTION_ID() AS sesion,
    USER() AS usuario_conectado,
    CURRENT_USER() AS usuario_autenticado;
    
    
USE licoreria_db;

SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;

START TRANSACTION;

UPDATE PRODUCTO
SET precio_venta = 26.00
WHERE id_producto = 1;

COMMIT;

UPDATE PRODUCTO
SET precio_venta = 25.00
WHERE id_producto = 1;

SELECT
    id_producto,
    nombre,
    precio_venta
FROM PRODUCTO
WHERE id_producto = 1;


USE licoreria_db;

UPDATE PRODUCTO
SET precio_venta = 26.00
WHERE id_producto = 1;

COMMIT;

SELECT precio_venta
FROM PRODUCTO
WHERE id_producto = 1;

UPDATE PRODUCTO
SET precio_venta = 25.00
WHERE id_producto = 1;

SELECT precio_venta
FROM PRODUCTO
WHERE id_producto = 1;