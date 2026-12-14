
USE licoreria_db;

CREATE TABLE MOVIMIENTO_INVENTARIO (

    id_movimiento INT AUTO_INCREMENT PRIMARY KEY,

    id_producto INT NOT NULL,

    tipo_movimiento ENUM(
        'ENTRADA',
        'SALIDA',
        'AJUSTE'
    ) NOT NULL,

    cantidad INT NOT NULL,

    stock_anterior INT NOT NULL,

    stock_nuevo INT NOT NULL,

    fecha_movimiento DATETIME
        NOT NULL DEFAULT CURRENT_TIMESTAMP,

    motivo VARCHAR(250) NOT NULL,

    id_venta INT NULL,

    id_pedido INT NULL,

    CONSTRAINT fk_movimiento_producto
        FOREIGN KEY (id_producto)
        REFERENCES PRODUCTO(id_producto)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_movimiento_venta
        FOREIGN KEY (id_venta)
        REFERENCES VENTA(id_venta)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_movimiento_pedido
        FOREIGN KEY (id_pedido)
        REFERENCES PEDIDO(id_pedido)
        ON DELETE RESTRICT
        ON UPDATE CASCADE

) ENGINE=InnoDB;

-- comprobacion del inventario 

DESCRIBE MOVIMIENTO_INVENTARIO;
SHOW TABLES;
