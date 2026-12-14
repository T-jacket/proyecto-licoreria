-- implementacion de los trigger 

-- implementacion de automatizacion de los inventarios por medio de triggers 

USE licoreria_db;

-- Revisar triggers existentes en DETALLE_VENTA
SHOW TRIGGERS
FROM licoreria_db
WHERE `Table` = 'DETALLE_VENTA';

-- Comprobar motores de almacenamiento
SELECT
    TABLE_NAME,
    ENGINE
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'licoreria_db'
AND TABLE_NAME IN (
    'PRODUCTO',
    'DETALLE_VENTA',
    'MOVIMIENTO_INVENTARIO'
);

USE licoreria_db;

DELIMITER //

CREATE TRIGGER trg_validar_detalle_venta
BEFORE INSERT ON DETALLE_VENTA
FOR EACH ROW
BEGIN
    DECLARE v_stock INT;
    DECLARE v_activo TINYINT;

    IF NEW.cantidad <= 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La cantidad debe ser mayor que cero.';
    END IF;

    SELECT stock_actual, activo
    INTO v_stock, v_activo
    FROM PRODUCTO
    WHERE id_producto = NEW.id_producto
    FOR UPDATE;

    IF v_activo <> 1 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El producto no esta activo.';
    END IF;

    IF v_stock < NEW.cantidad THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Stock insuficiente para realizar la venta.';
    END IF;
END//

DELIMITER ;

-- COMPROBACION DE LOS TRIGGERS 

SHOW TRIGGERS
FROM licoreria_db
WHERE `Table` = 'DETALLE_VENTA';


-- 2. Descontar inventario y registrar el movimiento

USE licoreria_db;

DELIMITER //

CREATE TRIGGER trg_descontar_stock_venta
AFTER INSERT ON DETALLE_VENTA
FOR EACH ROW
BEGIN
    DECLARE v_stock_nuevo INT;

    UPDATE PRODUCTO
    SET stock_actual = stock_actual - NEW.cantidad
    WHERE id_producto = NEW.id_producto
      AND stock_actual >= NEW.cantidad
      AND activo = 1;

    IF ROW_COUNT() <> 1 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'No se pudo actualizar el inventario.';
    END IF;

    SELECT stock_actual
    INTO v_stock_nuevo
    FROM PRODUCTO
    WHERE id_producto = NEW.id_producto;

    INSERT INTO MOVIMIENTO_INVENTARIO (
        id_producto,
        tipo_movimiento,
        cantidad,
        stock_anterior,
        stock_nuevo,
        motivo,
        id_venta
    )
    VALUES (
        NEW.id_producto,
        'SALIDA',
        NEW.cantidad,
        v_stock_nuevo + NEW.cantidad,
        v_stock_nuevo,
        CONCAT('Venta folio ', NEW.id_venta),
        NEW.id_venta
    );
END//

DELIMITER ;

-- resultados del trigger 1
SHOW TRIGGERS
FROM licoreria_db
WHERE `Table` = 'DETALLE_VENTA';

-- consultas previas y pruebas de referencia 
USE licoreria_db;

SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
ORDER BY id_producto;

-- pruebas temporales //////////////////

USE licoreria_db;

-- Iniciar una transacción
START TRANSACTION;

-- Crear una venta temporal
INSERT INTO VENTA (id_cliente, id_empleado)
VALUES (NULL, 1);

-- Guardar el folio generado
SET @id_venta_prueba = LAST_INSERT_ID();

-- Agregar dos unidades de Corona
-- Los triggers actuarán automáticamente

INSERT INTO DETALLE_VENTA (
    id_venta,
    id_producto,
    cantidad,
    precio_unitario
)
VALUES (
    @id_venta_prueba,
    1,
    2,
    25.00
);

-- Comprobar el detalle registrado
SELECT *
FROM DETALLE_VENTA
WHERE id_venta = @id_venta_prueba;

-- Comprobar el inventario actualizado
SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto = 1;

-- Comprobar el movimiento generado
SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_venta = @id_venta_prueba; 

-- revoke 
ROLLBACK;



USE licoreria_db;

DROP PROCEDURE IF EXISTS sp_recibir_pedido;

DELIMITER //

CREATE PROCEDURE sp_recibir_pedido(
    IN p_id_pedido INT
)
BEGIN
    DECLARE v_estado VARCHAR(15) DEFAULT NULL;
    DECLARE v_detalles INT DEFAULT 0;

    -- Controlar pedidos inexistentes
    DECLARE CONTINUE HANDLER FOR NOT FOUND
        SET v_estado = NULL;

    -- Revertir operaciones ante cualquier error
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT estado
    INTO v_estado
    FROM PEDIDO
    WHERE id_pedido = p_id_pedido
    FOR UPDATE;

    IF v_estado IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El pedido no existe.';
    END IF;

    IF v_estado = 'Recibido' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Este pedido ya fue recibido.';
    END IF;

    IF v_estado <> 'Pendiente' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El pedido no esta pendiente.';
    END IF;

    SELECT COUNT(*)
    INTO v_detalles
    FROM DETALLE_PEDIDO
    WHERE id_pedido = p_id_pedido;

    IF v_detalles = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El pedido no contiene productos.';
    END IF;

    UPDATE PRODUCTO pr
    INNER JOIN DETALLE_PEDIDO dp
        ON pr.id_producto = dp.id_producto
    SET pr.stock_actual = pr.stock_actual + dp.cantidad
    WHERE dp.id_pedido = p_id_pedido;

    INSERT INTO MOVIMIENTO_INVENTARIO (
        id_producto,
        tipo_movimiento,
        cantidad,
        stock_anterior,
        stock_nuevo,
        motivo,
        id_pedido
    )
    SELECT
        pr.id_producto,
        'ENTRADA',
        dp.cantidad,
        pr.stock_actual - dp.cantidad,
        pr.stock_actual,
        CONCAT('Recepcion del pedido ', p_id_pedido),
        p_id_pedido
    FROM DETALLE_PEDIDO dp
    INNER JOIN PRODUCTO pr
        ON dp.id_producto = pr.id_producto
    WHERE dp.id_pedido = p_id_pedido;

    UPDATE PEDIDO
    SET estado = 'Recibido',
        fecha_recepcion = CURDATE()
    WHERE id_pedido = p_id_pedido;

    COMMIT;
END//

DELIMITER ;

-- comprobacion 

SHOW PROCEDURE STATUS
WHERE Db = 'licoreria_db'
AND Name = 'sp_recibir_pedido';


USE licoreria_db;

SELECT
    p.id_pedido,
    p.estado,
    p.fecha_recepcion,
    COUNT(mi.id_movimiento) AS movimientos_entrada
FROM PEDIDO p
LEFT JOIN MOVIMIENTO_INVENTARIO mi
    ON p.id_pedido = mi.id_pedido
    AND mi.tipo_movimiento = 'ENTRADA'
WHERE p.id_pedido = 3
GROUP BY
    p.id_pedido,
    p.estado,
    p.fecha_recepcion;
    
USE licoreria_db;

CALL sp_recibir_pedido(3);




SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto IN (6, 7)
ORDER BY id_producto;

-- crear el procedimiento de ajustes 


USE licoreria_db;

DROP PROCEDURE IF EXISTS sp_ajustar_inventario;

DELIMITER //

CREATE PROCEDURE sp_ajustar_inventario(
    IN p_id_producto INT,
    IN p_stock_fisico INT,
    IN p_motivo VARCHAR(250)
)
BEGIN
    DECLARE v_stock_anterior INT DEFAULT NULL;
    DECLARE v_activo TINYINT DEFAULT NULL;
    DECLARE v_diferencia INT DEFAULT 0;

    -- Controlar productos inexistentes
    DECLARE CONTINUE HANDLER FOR NOT FOUND
        SET v_stock_anterior = NULL;

    -- Revertir cambios si ocurre un error
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Validar la cantidad física
    IF p_stock_fisico IS NULL OR p_stock_fisico < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El stock fisico no puede ser negativo.';
    END IF;

    -- Validar el motivo
    IF p_motivo IS NULL OR CHAR_LENGTH(TRIM(p_motivo)) = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Debes indicar el motivo del ajuste.';
    END IF;

    -- Consultar y bloquear el producto
    SELECT stock_actual, activo
    INTO v_stock_anterior, v_activo
    FROM PRODUCTO
    WHERE id_producto = p_id_producto
    FOR UPDATE;

    -- Comprobar que existe
    IF v_stock_anterior IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El producto no existe.';
    END IF;

    -- Comprobar que está activo
    IF v_activo <> 1 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'No se puede ajustar un producto inactivo.';
    END IF;

    -- Calcular la diferencia
    SET v_diferencia = p_stock_fisico - v_stock_anterior;

    -- Evitar movimientos innecesarios
    IF v_diferencia = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El stock ya coincide con el conteo fisico.';
    END IF;

    -- Actualizar el inventario
    UPDATE PRODUCTO
    SET stock_actual = p_stock_fisico
    WHERE id_producto = p_id_producto;

    -- Registrar el movimiento
    INSERT INTO MOVIMIENTO_INVENTARIO (
        id_producto,
        tipo_movimiento,
        cantidad,
        stock_anterior,
        stock_nuevo,
        motivo
    )
    VALUES (
        p_id_producto,
        'AJUSTE',
        ABS(v_diferencia),
        v_stock_anterior,
        p_stock_fisico,
        p_motivo
    );

    COMMIT;
END//

DELIMITER ;

-- verificacion 
SHOW PROCEDURE STATUS
WHERE Db = 'licoreria_db'
AND Name = 'sp_ajustar_inventario';

CALL sp_ajustar_inventario(
    6,
    14,
    'Prueba controlada de ajuste por conteo fisico'
);

SELECT
    id_producto,
    nombre,
    stock_actual
FROM PRODUCTO
WHERE id_producto = 6;

SELECT *
FROM MOVIMIENTO_INVENTARIO
WHERE id_producto = 6
ORDER BY id_movimiento DESC
LIMIT 3;

CALL sp_ajustar_inventario(
    6,
    14,
    'Prueba de stock sin diferencias'
);

-- integridad y consistencia 

USE licoreria_db;

SELECT
    id_producto,
    nombre,
    stock_actual,
    stock_minimo,
    activo
FROM PRODUCTO
WHERE stock_actual < 0
   OR stock_minimo < 0
   OR activo NOT IN (0, 1);

-- integridad de los movimientos 

SELECT
    id_movimiento,
    id_producto,
    tipo_movimiento,
    cantidad,
    stock_anterior,
    stock_nuevo,
    motivo
FROM MOVIMIENTO_INVENTARIO
WHERE cantidad <= 0
   OR stock_anterior < 0
   OR stock_nuevo < 0
   OR (tipo_movimiento = 'ENTRADA'
       AND stock_nuevo <> stock_anterior + cantidad)
   OR (tipo_movimiento = 'SALIDA'
       AND stock_nuevo <> stock_anterior - cantidad)
   OR (tipo_movimiento = 'AJUSTE'
       AND (stock_nuevo = stock_anterior
            OR cantidad <> ABS(stock_nuevo - stock_anterior)));
            
-- origen de los movimientos 

SELECT
    id_movimiento,
    tipo_movimiento,
    id_venta,
    id_pedido,
    motivo
FROM MOVIMIENTO_INVENTARIO
WHERE
    (tipo_movimiento = 'ENTRADA'
     AND (id_pedido IS NULL OR id_venta IS NOT NULL))
 OR (tipo_movimiento = 'SALIDA'
     AND (id_venta IS NULL OR id_pedido IS NOT NULL))
 OR (tipo_movimiento = 'AJUSTE'
     AND (id_venta IS NOT NULL OR id_pedido IS NOT NULL));
     
     

SELECT
    mi.id_movimiento,
    mi.id_pedido
FROM MOVIMIENTO_INVENTARIO mi
LEFT JOIN PEDIDO pe
    ON mi.id_pedido = pe.id_pedido
WHERE mi.id_pedido IS NOT NULL
  AND pe.id_pedido IS NULL;
  
USE licoreria_db;

SHOW CREATE TABLE MOVIMIENTO_INVENTARIO;

SHOW CREATE TABLE PRODUCTO;

SHOW CREATE TABLE DETALLE_VENTA;