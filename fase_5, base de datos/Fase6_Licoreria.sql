USE licoreria_db;

INSERT INTO PROVEEDOR
    (nombre, telefono, correo, direccion)
VALUES
    ('Distribuidora del Golfo', '2291234567',
     'ventas@golfo.example', 'Veracruz, Veracruz'),

    ('Bebidas y Licores del Puerto', '2292345678',
     'pedidos@puerto.example', 'Boca del Rio, Veracruz'),

    ('Comercializadora La Reserva', '2293456789',
     'contacto@lareserva.example', 'Xalapa, Veracruz');
     
     SELECT * FROM PROVEEDOR;

USE licoreria_db;

-- FASE 6: INSERCION DE PRODUCTOS

INSERT INTO PRODUCTO
    (nombre, categoria, precio_venta, stock_actual, stock_minimo, activo)
VALUES
    ('Cerveza corona Extra 355 ml',
     'Cerveza', 25.00, 36, 12, TRUE),

    ('Cerveza Modelo Especial 355 ml',
     'Cerveza', 28.00, 24, 12, TRUE),

    ('Tequila Jose Cuervo Especial Reposado 695 ml',
     'Tequila', 239.00, 8, 3, TRUE),

    ('Tequila El Jimador Reposado 700 ml',
     'Tequila', 189.00, 10, 3, TRUE),

    ('Ron Bacardi Carta Blanca 750 ml',
     'Ron', 249.00, 7, 3, TRUE),

    ('Vodka Smirnoff No. 21 750 ml',
     'Vodka', 225.00, 9, 3, TRUE),

    ('Whisky Black & White 700 ml',
     'Whisky', 279.00, 6, 2, TRUE),

    ('Vino tinto XA Domecq 750 ml',
     'Vino', 159.00, 5, 2, TRUE);

SELECT
    id_producto,
    nombre,
    categoria,
    precio_venta,
    stock_actual,
    stock_minimo,
    activo
FROM PRODUCTO
ORDER BY id_producto;

SELECT id_proveedor, nombre
FROM PROVEEDOR
ORDER BY id_proveedor;

INSERT INTO PEDIDO
    (id_proveedor, fecha_pedido, estado, fecha_recepcion, observaciones)
VALUES
    (1, '2026-10-05', 'Recibido', '2026-10-06',
     'Reposicion de cerveza y bebidas de alta rotacion'),

    (2, '2026-10-10', 'Recibido', '2026-10-12',
     'Compra de tequila y ron'),

    (3, '2026-10-17', 'Pendiente', NULL,
     'Solicitud de reposicion de vodka y whisky'),

    (1, '2026-10-20', 'Pendiente', NULL,
     'Pedido adicional de cerveza y vino');
     
     SELECT
    id_pedido,
    id_proveedor,
    fecha_pedido,
    estado,
    fecha_recepcion,
    observaciones
FROM PEDIDO
ORDER BY id_pedido;

SELECT
    id_producto,
    nombre,
    precio_venta
FROM PRODUCTO
ORDER BY id_producto;

INSERT INTO DETALLE_PEDIDO
    (id_pedido, id_producto, cantidad, costo_unitario)
VALUES
    (1, 1, 24, 15.00),
    (1, 2, 12, 18.00),
    (1, 3,  4, 165.00),

    (2, 4,  6, 135.00),
    (2, 5,  4, 185.00),
    (2, 1, 24, 15.00),

    (3, 6,  6, 165.00),
    (3, 7,  3, 210.00),

    (4, 8,  6, 110.00),
    (4, 2, 24, 18.00);
    
    SELECT
    id_pedido,
    id_producto,
    cantidad,
    costo_unitario,
    cantidad * costo_unitario AS importe
FROM DETALLE_PEDIDO
ORDER BY id_pedido, id_producto;

-- revision
USE licoreria_db;

SELECT 'PROVEEDOR' AS tabla, COUNT(*) AS registros
FROM PROVEEDOR

UNION ALL

SELECT 'PRODUCTO', COUNT(*)
FROM PRODUCTO

UNION ALL

SELECT 'PEDIDO', COUNT(*)
FROM PEDIDO

UNION ALL

SELECT 'DETALLE_PEDIDO', COUNT(*)
FROM DETALLE_PEDIDO;
