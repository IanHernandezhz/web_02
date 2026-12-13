import os
from functools import wraps
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for
from modelo.dao.producto_dao import ProductoDAO
from modelo.dao.usuario_dao import UsuarioDAO

load_dotenv(override=True)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave_secreta_desarrollo_123")


def requiere_login(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if "usuario" not in session:
            flash("Debes iniciar sesión para acceder a esta sección.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorada


def _validar_datos_producto(clave, descripcion, unidad, precio_raw, existencia_raw):
    if not clave or len(clave) > 6:
        return None, "La clave es obligatoria y máximo de 6 caracteres."
    if not descripcion or len(descripcion) > 80:
        return None, "La descripción es obligatoria y máximo de 80 caracteres."
    if not unidad or len(unidad) > 10:
        return None, "La unidad es obligatoria y máximo de 10 caracteres."

    try:
        precio = float(precio_raw)
        existencia = int(existencia_raw)
    except (TypeError, ValueError):
        return None, "Precio y existencia deben ser números válidos."

    if precio < 0 or existencia < 0:
        return None, "Precio y existencia no pueden ser negativos."

    return (precio, existencia), None


def _mensaje_error_amigable(detalle):
    texto = str(detalle or "").lower()
    if "producto_pkey" in texto or "ya existe la llave" in texto or "duplicate key" in texto:
        return "Ya existe un producto con esa clave."
    return "No se pudo guardar el producto. Revisa los datos e intenta de nuevo."


@app.route("/")
def home():
    return render_template(
        "index.html",
        titulo="Inicio",
        mensaje="Bienvenido a la Biblioteca Universitaria",
    )


@app.route("/catalogo")
def catalogo():
    return render_template(
        "catalogo.html",
        titulo="Catálogo",
        mensaje="Explora los materiales disponibles en nuestra biblioteca",
    )


@app.route("/servicios")
def servicios():
    return render_template(
        "servicios.html",
        titulo="Servicios",
        mensaje="Conoce los servicios que tenemos para ti",
    )


@app.route("/contacto")
def contacto():
    return render_template(
        "contacto.html",
        titulo="Contacto",
        mensaje="Estamos aquí para resolver tus dudas",
    )


@app.route("/productos")
@requiere_login
def productos():
    dao = ProductoDAO()
    clave_busqueda = request.args.get("buscar_clave", "").strip()

    if clave_busqueda:
        encontrado = dao.buscar(clave_busqueda)
        lista_productos = [encontrado] if encontrado else []
        if not encontrado:
            flash(f"No se encontró un producto con la clave '{clave_busqueda}'.", "warning")
    else:
        resultado = dao.consultar()
        lista_productos = resultado if resultado else []

    return render_template(
        "productos.html",
        titulo="Productos",
        productos=lista_productos,
        producto_editar=None,
        buscar_clave=clave_busqueda,
    )


@app.route("/productos/nuevo", methods=["GET", "POST"])
@requiere_login
def nuevo_producto():
    if request.method == "POST":
        clave = request.form.get("clave", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        unidad = request.form.get("unidad", "").strip()
        precio_raw = request.form.get("precio", "").strip()
        existencia_raw = request.form.get("existencia", "").strip()

        datos_form = {
            "clave": clave,
            "descripcion": descripcion,
            "unidad": unidad,
            "precio": precio_raw,
            "existencia": existencia_raw,
        }

        valores_num, error_msg = _validar_datos_producto(
            clave, descripcion, unidad, precio_raw, existencia_raw
        )
        if error_msg:
            flash(error_msg, "danger")
            return render_template(
                "producto_form.html",
                titulo="Nuevo producto",
                datos=datos_form,
                producto_editar=None,
            )

        precio, existencia = valores_num

        try:
            dao = ProductoDAO()
            resultado = dao.insertar(clave, descripcion, unidad, precio, existencia)
            if resultado is False or resultado is None:
                flash("No se pudo guardar el producto.", "danger")
                return render_template(
                    "producto_form.html",
                    titulo="Nuevo producto",
                    datos=datos_form,
                    producto_editar=None,
                )

            texto_res = str(resultado).strip()
            if "error" in texto_res.lower() or "ya existe" in texto_res.lower() or "llave duplicada" in texto_res.lower():
                flash(_mensaje_error_amigable(texto_res), "danger")
                return render_template(
                    "producto_form.html",
                    titulo="Nuevo producto",
                    datos=datos_form,
                    producto_editar=None,
                )

            flash(texto_res if texto_res else "Producto guardado.", "success")
            return redirect(url_for("productos"))
        except Exception as e:
            flash(_mensaje_error_amigable(e), "danger")
            return render_template(
                "producto_form.html",
                titulo="Nuevo producto",
                datos=datos_form,
                producto_editar=None,
            )

    return render_template(
        "producto_form.html",
        titulo="Nuevo producto",
        datos={},
        producto_editar=None,
    )


@app.route("/productos/guardar", methods=["POST"])
@requiere_login
def guardar_producto():
    modo = request.form.get("modo", "insertar")
    clave = request.form.get("clave", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    unidad = request.form.get("unidad", "").strip()
    precio_raw = request.form.get("precio", "").strip()
    existencia_raw = request.form.get("existencia", "").strip()

    valores_num, error_msg = _validar_datos_producto(
        clave, descripcion, unidad, precio_raw, existencia_raw
    )
    if error_msg:
        flash(error_msg, "danger")
        return redirect(url_for("productos"))

    precio, existencia = valores_num
    dao = ProductoDAO()

    try:
        if modo == "editar":
            ok = dao.modificar(clave, descripcion, unidad, precio, existencia)
            if ok:
                flash("Producto actualizado.", "success")
            else:
                flash("No se pudo actualizar el producto.", "danger")
        else:
            ok = dao.insertar(clave, descripcion, unidad, precio, existencia)
            if ok:
                flash("Producto guardado.", "success")
            else:
                flash("Ya existe un producto con esa clave.", "danger")
    except Exception as e:
        flash(_mensaje_error_amigable(e), "danger")

    return redirect(url_for("productos"))


@app.route("/productos/editar/<clave>")
@requiere_login
def editar_producto(clave):
    dao = ProductoDAO()
    producto = dao.buscar(clave)
    if not producto:
        flash("El producto no existe.", "warning")
        return redirect(url_for("productos"))

    resultado = dao.consultar()
    lista_productos = resultado if resultado else []

    return render_template(
        "productos.html",
        titulo="Editar producto",
        productos=lista_productos,
        producto_editar=producto,
        buscar_clave="",
    )


@app.route("/productos/eliminar/<clave>", methods=["POST"])
@requiere_login
def eliminar_producto(clave):
    dao = ProductoDAO()
    try:
        ok = dao.eliminar(clave)
        if ok:
            flash("Producto eliminado.", "success")
        else:
            flash("No se pudo eliminar el producto.", "danger")
    except Exception as e:
        flash(_mensaje_error_amigable(e), "danger")
    return redirect(url_for("productos"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nickname = request.form.get("nickname", "").strip()
        password = request.form.get("password", "")

        dao = UsuarioDAO()
        usuario = dao.validar_usuario(nickname, password)

        if usuario:
            session["usuario"] = usuario["nickname"]
            session["nombre"] = usuario["nombre"]
            flash(f"Bienvenido, {usuario['nombre']}.", "success")
            return redirect(url_for("productos"))

        flash("Usuario o contraseña incorrectos.", "danger")
        return render_template("login.html", titulo="Iniciar sesión")

    return render_template("login.html", titulo="Iniciar sesión")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5000, host="0.0.0.0")
