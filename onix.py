from flask import Flask, flash, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
from flask_login import LoginManager , login_user, login_required, current_user, logout_user
from config import config
from werkzeug.security import generate_password_hash

onixApp = Flask(__name__)
onixApp.config.from_object(config['Development'])
db = MySQL(onixApp)


@onixApp.route("/")
def home():
    return render_template('/home.html')

@onixApp.route('/signup', methods=['GET', 'POST'])
def signup():
        if request.method == 'POST':
            nombre = request.form['nombre']
            correo = request.form['correo']
            clave = request.form['clave']
            claveCifrada = generate_password_hash(clave)
            regUsuario = db.connection.cursor()
            regUsuario.execute("INSERT INTO usuario (nombre, correo, clave) VALUES (%s,%s,%s)", (nombre, correo, claveCifrada))
            db.connection.commit()
            regUsuario.close()
                    

        
            return render_template('home.html') 
        else :
            return render_template('home.html')

@onixApp.route('/signout',methods=['GET','POST'])
def signout():
    logout_user()
    return redirect(url_for('home'))

@onixApp.route('/home_admin', methods=['GET', 'POST'])
@login_required
def home_admin():
    return render_template('admin.html')

@onixApp.route('/home_user', methods=['GET', 'POST'])
@login_required
def home_user():
    selServicio = db.connection.cursor()
    selServicio.execute("SELECT * FROM servicio")
    p = selServicio.fetchall()
    selServicio.close()
    return render_template('user.html', servicios=p)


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














if __name__ == "__main__":
    onixApp.run(port=5050, debug=True)