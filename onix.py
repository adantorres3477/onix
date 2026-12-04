from flask import Flask, flash, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
from models.entities.User import User 
from flask_login import LoginManager , login_user, login_required, current_user, logout_user
from config import config
from werkzeug.security import generate_password_hash
from models.ModelUser import ModelUser
from flask_mail import Mail, Message

onixApp = Flask(__name__)
onixApp.config.from_object(config['Development'])
db = MySQL(onixApp)
adminUsuario = LoginManager(onixApp)


@adminUsuario.user_loader
def agregarUsuario(id):
    return ModelUser.get_by_id(db, id)

mail = Mail(onixApp)


def enviar_correo_bienvenida(correo, nombre):
    if not onixApp.config.get('MAIL_USERNAME') or not onixApp.config.get('MAIL_PASSWORD'):
        return
    mensaje = Message(
        subject=f"¡Bienvenido a nuestra tienda virtual, {nombre}!",
        recipients=[correo],
        body=f"Hola {nombre},\n\n¡Gracias por registrarte! Nos alegra tenerte con nosotros."
    )
    mail.send(mensaje)

@onixApp.route("/")
def home():
    return render_template('home.html')

@onixApp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        clave   = request.form['clave']
        claveCifrada = generate_password_hash(clave)
        regUsuario = db.connection.cursor()
        regUsuario.execute("INSERT INTO usuario (nombre,correo,clave) VALUES (%s, %s, %s)", (nombre,correo,claveCifrada))
        db.connection.commit()
        regUsuario.close()
        try:
            enviar_correo_bienvenida(correo, nombre)
            return "Usuario registrado y correo de bienvenida enviado."
        except Exception as e:
            print(f"No se pudo enviar el correo: {e}")
            return redirect(url_for('home'))
        else:
            return render_template('home.html')
    

@onixApp.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        usuario = User(0, None, request.form['correo'], request.form['clave'], None)
        usuarioAutenticado = ModelUser.signin(db, usuario)
        if usuarioAutenticado is not None:
            if usuarioAutenticado.clave:
                login_user(usuarioAutenticado)
                if usuarioAutenticado.perfil == 'A':
                    return redirect(url_for('home_admin'))
                else:
                    return redirect(url_for('home_user'))
            else:
                flash('Contraseña incorrecta')
                return redirect(url_for('home'))
        else:
            flash('Usuario inexistente')
            return redirect(url_for('home'))
    else:
        return render_template('home.html')
    
@onixApp.route('/signout',methods=['GET','POST'])
def signout():
    logout_user()
    return redirect(url_for('home'))

@onixApp.route('/home_admin', methods=['GET', 'POST'])
def home_admin():
    if current_user.perfil == 'A':
            return render_template('admin.html')
    else:
         flash('No tiene permisos para acceder a esta página')
    return redirect(url_for('home'))

@onixApp.route('/home_user', methods=['GET', 'POST'])
@login_required
def home_user():
    selServicio = db.connection.cursor()
    selServicio.execute("SELECT * FROM producto")
    p = selServicio.fetchall()
    selServicio.close()
    return render_template('User.html', producto=p)


@onixApp.route('/sUsuario', methods=['GET', 'POST'])
@login_required
def sUsuario():
    if current_user.perfil == 'A':
        selUsuario = db.connection.cursor()
        selUsuario.execute("SELECT * FROM usuario")
        u = selUsuario.fetchall()
        selUsuario.close()
        return render_template('users.html', usuarios=u)
    else:
        flash('No tiene permisos para acceder a esta página')
        return redirect(url_for('home'))


@onixApp.route('/iUsuario', methods=['GET', 'POST'])
@login_required
def iUsuario():
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre = request.form['nombre']
        correo = request.form['correo']
        clave  = request.form['clave']
        claveCifrada = generate_password_hash(clave)
        perfil = request.form['perfil']
        regUsuario = db.connection.cursor()
        regUsuario.execute("INSERT INTO usuario (nombre, correo, clave, perfil) VALUES (%s, %s, %s, %s)", (nombre, correo, claveCifrada, perfil))
        db.connection.commit()
        regUsuario.close()
        flash('Usuario registrado correctamente')
        return redirect(url_for('sUsuario'))
    else:
        return redirect(url_for('home'))

@onixApp.route('/uUsuario/<int:id>', methods=['GET', 'POST'])
@login_required
def uUsuario(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre = request.form['nombre']
        correo = request.form['correo']
        perfil = request.form['perfil']
        actUsuario = db.connection.cursor()
        actUsuario.execute("UPDATE usuario SET nombre=%s, correo=%s, perfil=%s WHERE id=%s", (nombre, correo, perfil, id))
        db.connection.commit()
        actUsuario.close()
        flash("Usuario actualizado exitosamente")
        return redirect(url_for('sUsuario'))
    else:
        return redirect(url_for('home'))


@onixApp.route('/dUsuario/<int:id>', methods=['GET', 'POST'])
@login_required
def dUsuario(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        delUsuario = db.connection.cursor()
        delUsuario.execute("DELETE FROM usuario WHERE id=%s", (id,))
        db.connection.commit()
        delUsuario.close()
        flash('Usuario eliminado correctamente')
        return redirect(url_for('sUsuario'))
    else:
        return redirect(url_for('home'))

@onixApp.route('/sProducto')
def sProducto():
    selProducto = db.connection.cursor()
    selProducto.execute("SELECT * FROM producto") 
    p=selProducto.fetchall()
    selProducto.close()
    return render_template('productos.html', producto=p)


@onixApp.route('/iProducto', methods=['GET', 'POST'])
@login_required
def iProducto():
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre = request.form['nombre']
        categoria = request.form['categoria']
        precio = request.form['precio']
        tallas = request.form['tallas']
        colores = request.form['colores']
        stock = request.form['stock']
        imagen = request.form['imagen']
        regProducto = db.connection.cursor()
        regProducto.execute(
            "INSERT INTO producto (nombre, categoría, precio, tallas, colores, stock, imagen) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (nombre, categoria, precio, tallas, colores, stock, imagen)
        )
        db.connection.commit()
        regProducto.close()
        flash('Producto registrado correctamente')
        return redirect(url_for('sProducto'))
    else:
        return redirect(url_for('home'))


@onixApp.route('/dProducto/<int:id>', methods=['GET', 'POST'])
@login_required
def dProducto(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        delProducto = db.connection.cursor()
        delProducto.execute("DELETE FROM producto WHERE id_producto=%s", (id,))
        db.connection.commit()
        delProducto.close()
        flash('Producto correctamente eliminado')
        return redirect(url_for('sProducto'))
    else:
        return redirect(url_for('home'))











if __name__ == "__main__":
    onixApp.run(port=6969, debug=True)