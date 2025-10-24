# auth_routes.py CORREGIDO
from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
from user_models import UserModel
from password_recovery import PasswordRecovery
from email_service import EmailService

auth_bp = Blueprint('auth', __name__)

# QUITA esta línea: db = Database()  # Asumiendo que tienes esta instancia

# En su lugar, inicializa los servicios dentro de las funciones
user_model = None
password_recovery = None
email_service = None

def init_auth_services(db):
    """Inicializar servicios con la base de datos"""
    global user_model, password_recovery, email_service
    user_model = UserModel(db)
    password_recovery = PasswordRecovery(db)
    email_service = EmailService()

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Solicitar recuperación de contraseña"""
    if user_model is None:
        return "Error: Servicios no inicializados", 500
        
    if request.method == 'POST':
        email = request.form['email']
        
        # Crear token de recuperación
        token = password_recovery.create_recovery_token(email)
        
        if token:
            # Enviar email de recuperación
            email_service.send_password_recovery_email(email, token)
        
        # Siempre mostrar mismo mensaje por seguridad
        return render_template('forgot_password.html', 
                             message="Si el email existe en nuestro sistema, recibirás un enlace para recuperar tu contraseña.")
    
    return render_template('forgot_password.html')

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Restablecer contraseña con token"""
    if user_model is None:
        return "Error: Servicios no inicializados", 500
        
    token = request.args.get('token')
    
    if not token:
        return redirect(url_for('auth.forgot_password'))
    
    # Validar token
    token_data = password_recovery.validate_token(token)
    if not token_data:
        return render_template('reset_password.html', 
                             error="El enlace ha expirado o es inválido.", 
                             valid=False)
    
    if request.method == 'POST':
        new_password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if new_password != confirm_password:
            return render_template('reset_password.html', 
                                 error="Las contraseñas no coinciden.", 
                                 valid=True, token=token)
        
        if len(new_password) < 6:
            return render_template('reset_password.html',
                                 error="La contraseña debe tener al menos 6 caracteres.",
                                 valid=True, token=token)
        
        # Cambiar contraseña
        if password_recovery.use_token(token, new_password):
            return render_template('reset_password.html', 
                                 success="Contraseña restablecida exitosamente. Ya puedes iniciar sesión.",
                                 valid=False)
        else:
            return render_template('reset_password.html', 
                                 error="Error al restablecer la contraseña.", 
                                 valid=True, token=token)
    
    return render_template('reset_password.html', valid=True, token=token)