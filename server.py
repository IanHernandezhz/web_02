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
            flash(f"No se encontró ningún producto con la clave '{clave_busqueda}'.", "warning")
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


@app.route("/productos/guardar", methods=["POST"])
@requiere_login
def guardar_producto():
    modo = request.form.get("modo", "insertar")
    clave = request.form.get("clave", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    unidad = request.form.get("unidad", "").strip()

    try:
        precio = float(request.form.get("precio", "0"))
        existencia = int(request.form.get("existencia", "0"))
    except ValueError:
        flash("Precio y existencia deben ser valores numéricos válidos.", "danger")
        return redirect(url_for("productos"))

    dao = ProductoDAO()

    if modo == "editar":
        ok = dao.modificar(clave, descripcion, unidad, precio, existencia)
        if ok:
            flash("Producto actualizado correctamente.", "success")
        else:
            flash("No se pudo actualizar el producto.", "danger")
    else:
        ok = dao.insertar(clave, descripcion, unidad, precio, existencia)
        if ok:
            flash("Producto agregado correctamente.", "success")
        else:
            flash("No se pudo agregar el producto (verifica que la clave no exista).", "danger")

    return redirect(url_for("productos"))


@app.route("/productos/editar/<clave>")
@requiere_login
def editar_producto(clave):
    dao = ProductoDAO()
    producto = dao.buscar(clave)
    if not producto:
        flash("El producto solicitado no existe.", "warning")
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
    ok = dao.eliminar(clave)
    if ok:
        flash("Producto eliminado correctamente.", "success")
    else:
        flash("No se pudo eliminar el producto.", "danger")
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
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5000, host="0.0.0.0")
