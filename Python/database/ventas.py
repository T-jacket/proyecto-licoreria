
from conexion import conectar


# ==========================================
# 1. OBTENER PRODUCTOS DISPONIBLES PARA VENTA
# ==========================================

def obtener_productos_venta():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        consulta = """
            SELECT
                id_producto,
                nombre,
                categoria,
                precio_venta,
                stock_actual
            FROM PRODUCTO
            WHERE activo = 1
              AND stock_actual > 0
            ORDER BY nombre;
        """

        cursor.execute(consulta)
        productos = cursor.fetchall()

        return productos

    except Exception as error:
        print("Error al consultar productos para venta:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# 2. REGISTRAR UNA VENTA
# ==========================================

def registrar_venta(id_cliente, id_empleado, productos, confirmar=True):
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor()

        # Iniciar transaccion
        conexion.start_transaction()

        # ----------------------------------
        # VALIDAR EMPLEADO
        # ----------------------------------

        if type(id_empleado) is not int or id_empleado <= 0:
            raise Exception("El ID del empleado no es valido.")

        cursor.execute(
            """
            SELECT id_empleado
            FROM EMPLEADO
            WHERE id_empleado = %s;
            """,
            (id_empleado,)
        )

        if cursor.fetchone() is None:
            raise Exception("El empleado indicado no existe.")

        # ----------------------------------
        # VALIDAR CLIENTE
        # ----------------------------------

        if id_cliente is not None:

            if type(id_cliente) is not int or id_cliente <= 0:
                raise Exception("El ID del cliente no es valido.")

            cursor.execute(
                """
                SELECT id_cliente
                FROM CLIENTE
                WHERE id_cliente = %s;
                """,
                (id_cliente,)
            )

            if cursor.fetchone() is None:
                raise Exception("El cliente indicado no existe.")

        # ----------------------------------
        # VALIDAR LISTA DE PRODUCTOS
        # ----------------------------------

        if not isinstance(productos, list) or not productos:
            raise Exception("La venta debe contener productos.")

        ids_productos = []

        for producto in productos:

            if not isinstance(producto, dict):
                raise Exception("Los datos de un producto no son validos.")

            id_producto = producto.get("id_producto")
            cantidad = producto.get("cantidad")

            if type(id_producto) is not int or id_producto <= 0:
                raise Exception("El ID de un producto no es valido.")

            if type(cantidad) is not int or cantidad <= 0:
                raise Exception("La cantidad debe ser un entero positivo.")

            if id_producto in ids_productos:
                raise Exception("Hay productos repetidos en la venta.")

            ids_productos.append(id_producto)

        # ----------------------------------
        # REGISTRAR VENTA PRINCIPAL
        # ----------------------------------

        cursor.execute(
            """
            INSERT INTO VENTA (id_cliente, id_empleado)
            VALUES (%s, %s);
            """,
            (id_cliente, id_empleado)
        )

        id_venta = cursor.lastrowid

        # ----------------------------------
        # REGISTRAR DETALLES DE LA VENTA
        # ----------------------------------

        consulta_detalle = """
            INSERT INTO DETALLE_VENTA
                (id_venta, id_producto, cantidad, precio_unitario)
            VALUES (%s, %s, %s, %s);
        """

        total = 0

        for producto in productos:

            id_producto = producto["id_producto"]
            cantidad = producto["cantidad"]

            # Consultar precio y estado del producto
            cursor.execute(
                """
                SELECT precio_venta
                FROM PRODUCTO
                WHERE id_producto = %s
                  AND activo = 1;
                """,
                (id_producto,)
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception(
                    f"El producto {id_producto} no existe o esta inactivo."
                )

            precio = resultado[0]

            # Calcular importe
            total += precio * cantidad

            # El trigger valida y descuenta las existencias
            cursor.execute(
                consulta_detalle,
                (id_venta, id_producto, cantidad, precio)
            )

        # ----------------------------------
        # CONFIRMAR O REVERTIR TRANSACCION
        # ----------------------------------

        if confirmar:
            conexion.commit()
        else:
            conexion.rollback()

        return {
            "id_venta": id_venta,
            "total": total,
            "confirmada": confirmar
        }

    except Exception as error:
        conexion.rollback()
        print("Error al registrar la venta:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()
