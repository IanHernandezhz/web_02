import re
from decimal import Decimal, InvalidOperation
from modelo.conexion.conexionbd import ConexionBD


class ProductoDAO:
    ESQUEMA = "inventario"

    def _esquema_seguro(self):
        esquema = (self.ESQUEMA or "inventario").strip()
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", esquema):
            raise ValueError("Nombre de esquema no válido.")
        return esquema

    def _limpiar_fila(self, fila):
        if not fila:
            return None
        producto = dict(fila)
        if "clave" in producto and isinstance(producto["clave"], str):
            producto["clave"] = producto["clave"].strip()
        if "unidad" in producto and isinstance(producto["unidad"], str):
            producto["unidad"] = producto["unidad"].strip()
        if "descripcion" in producto and isinstance(producto["descripcion"], str):
            producto["descripcion"] = producto["descripcion"].strip()
        if "precio" in producto and producto["precio"] is not None:
            if isinstance(producto["precio"], str):
                limpio = producto["precio"].replace("$", "").replace(",", "").strip()
                try:
                    producto["precio"] = Decimal(limpio)
                except InvalidOperation:
                    pass
            else:
                producto["precio"] = Decimal(str(producto["precio"]))
        return producto

    def _formatear_precio_param(self, precio):
        if isinstance(precio, Decimal):
            return precio
        if isinstance(precio, (int, float)):
            return Decimal(str(precio))
        if isinstance(precio, str):
            limpio = precio.replace("$", "").replace(",", "").strip()
            return Decimal(limpio)
        raise ValueError("El precio no tiene un formato numérico válido.")

    def _obtener_mensaje_aviso(self, bd, por_defecto):
        avisos = bd.obtener_avisos()
        if avisos:
            return " | ".join(avisos)
        return por_defecto

    def consultar(self):
        bd = ConexionBD()
        try:
            if not bd.conectar():
                return []
            esquema = self._esquema_seguro()
            conn = bd.obtener_conexion()
            with conn.cursor() as cur:
                cur.execute(f"SELECT * FROM {esquema}.fn_consultar_productos()")
                filas = cur.fetchall()
            bd.confirmar()
            return [self._limpiar_fila(fila) for fila in filas]
        except Exception as e:
            bd.deshacer()
            print(f"Error al consultar productos: {e}")
            return []
        finally:
            bd.desconectar()

    def buscar(self, clave):
        bd = ConexionBD()
        try:
            if not bd.conectar():
                return None
            esquema = self._esquema_seguro()
            conn = bd.obtener_conexion()
            clave_limpia = clave.strip() if isinstance(clave, str) else clave
            with conn.cursor() as cur:
                cur.execute(
                    f"SELECT * FROM {esquema}.fn_buscar_producto(%s)",
                    (clave_limpia,),
                )
                fila = cur.fetchone()
            bd.confirmar()
            return self._limpiar_fila(fila)
        except Exception as e:
            bd.deshacer()
            print(f"Error al buscar producto: {e}")
            return None
        finally:
            bd.desconectar()

    def insertar(self, clave, descripcion, unidad, precio, existencia):
        bd = ConexionBD()
        try:
            if not bd.conectar():
                return "No se pudo conectar a la base de datos."
            esquema = self._esquema_seguro()
            conn = bd.obtener_conexion()
            clave_limpia = clave.strip() if isinstance(clave, str) else clave
            desc_limpia = descripcion.strip() if isinstance(descripcion, str) else descripcion
            unidad_limpia = unidad.strip() if isinstance(unidad, str) else unidad
            precio_num = self._formatear_precio_param(precio)
            existencia_num = int(existencia)

            with conn.cursor() as cur:
                cur.execute(
                    f"CALL {esquema}.sp_insertar_producto(%s, %s, %s, %s::money, %s)",
                    (clave_limpia, desc_limpia, unidad_limpia, precio_num, existencia_num),
                )
            bd.confirmar()
            return self._obtener_mensaje_aviso(bd, "Operación de inserción ejecutada.")
        except Exception as e:
            bd.deshacer()
            avisos = bd.obtener_avisos()
            if avisos:
                return f"{' | '.join(avisos)} ({e})"
            return f"Error al insertar producto: {e}"
        finally:
            bd.desconectar()

    def modificar(self, clave, descripcion, unidad, precio, existencia):
        bd = ConexionBD()
        try:
            if not bd.conectar():
                return "No se pudo conectar a la base de datos."
            esquema = self._esquema_seguro()
            conn = bd.obtener_conexion()
            clave_limpia = clave.strip() if isinstance(clave, str) else clave
            desc_limpia = descripcion.strip() if isinstance(descripcion, str) else descripcion
            unidad_limpia = unidad.strip() if isinstance(unidad, str) else unidad
            precio_num = self._formatear_precio_param(precio)
            existencia_num = int(existencia)

            with conn.cursor() as cur:
                cur.execute(
                    f"CALL {esquema}.sp_modificar_producto(%s, %s, %s, %s::money, %s)",
                    (clave_limpia, desc_limpia, unidad_limpia, precio_num, existencia_num),
                )
            bd.confirmar()
            return self._obtener_mensaje_aviso(bd, "Operación de modificación ejecutada.")
        except Exception as e:
            bd.deshacer()
            avisos = bd.obtener_avisos()
            if avisos:
                return f"{' | '.join(avisos)} ({e})"
            return f"Error al modificar producto: {e}"
        finally:
            bd.desconectar()

    def eliminar(self, clave):
        bd = ConexionBD()
        try:
            if not bd.conectar():
                return "No se pudo conectar a la base de datos."
            esquema = self._esquema_seguro()
            conn = bd.obtener_conexion()
            clave_limpia = clave.strip() if isinstance(clave, str) else clave

            with conn.cursor() as cur:
                cur.execute(
                    f"CALL {esquema}.sp_eliminar_producto(%s)",
                    (clave_limpia,),
                )
            bd.confirmar()
            return self._obtener_mensaje_aviso(bd, "Operación de eliminación ejecutada.")
        except Exception as e:
            bd.deshacer()
            avisos = bd.obtener_avisos()
            if avisos:
                return f"{' | '.join(avisos)} ({e})"
            return f"Error al eliminar producto: {e}"
        finally:
            bd.desconectar()
