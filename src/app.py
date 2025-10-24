import os
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__, 
            template_folder='../resources/templates',
            static_folder='../resources/static')

app.secret_key = os.getenv('SECRET_KEY')

# Configuración
UPLOAD_FOLDER = 'uploads/payments'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Importar modelos y rutas después de crear app
from models import Database
from user_models import UserModel, RegistrationModel
from auth_routes import auth_bp, init_auth_services
from admin_routes import admin_bp

# Inicializar base de datos
db = Database()
user_model = UserModel(db.db)
registration_model = RegistrationModel(db.db)

# INICIALIZAR SERVICIOS DE AUTH ← AÑADE ESTO
init_auth_services(db.db)

# Registrar blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)

# El resto de tus rutas...
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        try:
            user_id = user_model.create_user(email, password)
            session['user_id'] = user_id
            return jsonify({'success': True, 'message': 'Usuario creado exitosamente'})
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)})
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user_id = user_model.authenticate_user(email, password)
        if user_id:
            session['user_id'] = user_id
            return jsonify({'success': True, 'message': 'Login exitoso'})
        else:
            return jsonify({'success': False, 'message': 'Credenciales inválidas'})
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    
    # Usar string ID directamente
    user_registrations = list(db.db.registrations.find({
        'user_id': session['user_id']
    }))
    
    return render_template('dashboard.html', registrations=user_registrations)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    # Crear directorios si no existen
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(host='0.0.0.0', port=5000, debug=True)