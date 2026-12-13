import os
from functools import wraps
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for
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
    return render_template(
        "productos.html",
        titulo="Productos",
        productos=[],
    )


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
            return redirect(url_for("home"))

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
