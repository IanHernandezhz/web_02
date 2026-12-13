from modelo.conexion.conexionbd import ConexionBD


class UsuarioDAO:
    def _limpiar_usuario(self, fila):
        if not fila:
            return None
        usuario = dict(fila)
        if "nickname" in usuario and isinstance(usuario["nickname"], str):
            usuario["nickname"] = usuario["nickname"].strip()
        if "nombre" in usuario and isinstance(usuario["nombre"], str):
            usuario["nombre"] = usuario["nombre"].strip()
        return usuario

    def validar_usuario(self, nickname, password):
        bd = ConexionBD()
        try:
            if not bd.conectar():
                return None
            conn = bd.obtener_conexion()
            nick_limpio = nickname.strip() if isinstance(nickname, str) else nickname
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mantenimiento.fn_validar_usuario(%s, %s)",
                    (nick_limpio, password),
                )
                fila = cur.fetchone()
            bd.confirmar()
            return self._limpiar_usuario(fila)
        except Exception as e:
            bd.deshacer()
            print(f"Error al validar usuario: {e}")
            return None
        finally:
            bd.desconectar()
