from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from datetime import datetime

# NO importar bson directamente, usar string IDs
from models import Database

# Inicializar base de datos
db = Database()

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Simulación de autenticación admin
ADMIN_USERS = {
    'admin': 'admin123'
}

@admin_bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username in ADMIN_USERS and ADMIN_USERS[username] == password:
            session['admin_logged_in'] = True
            session['admin_user'] = username
            return redirect(url_for('admin.dashboard'))
        else:
            return render_template('admin_login.html', error='Credenciales inválidas')
    
    return render_template('admin_login.html')

@admin_bp.route('/dashboard')
def dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))
    
    # Estadísticas
    total_registrations = db.db.registrations.count_documents({})
    pending_registrations = db.db.registrations.count_documents({'status': 'pending'})
    approved_registrations = db.db.registrations.count_documents({'status': 'approved'})
    
    # Registros pendientes
    pending_list = list(db.db.registrations.find({'status': 'pending'}).sort('registration_date', 1))
    
    return render_template('admin_dashboard.html',
                         total=total_registrations,
                         pending=pending_registrations,
                         approved=approved_registrations,
                         registrations=pending_list)

@admin_bp.route('/validate-registration/<registration_id>', methods=['POST'])
def validate_registration(registration_id):
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'No autorizado'})
    
    action = request.json.get('action')  # 'approve' or 'reject'
    notes = request.json.get('notes', '')
    
    update_data = {
        'status': 'approved' if action == 'approve' else 'rejected',
        'validated_by': session.get('admin_user'),
        'validation_date': datetime.utcnow(),
        'notes': notes
    }
    
    # Usar string ID directamente (MongoDB lo convierte automáticamente)
    result = db.db.registrations.update_one(
        {'_id': registration_id},
        {'$set': update_data}
    )
    
    if result.modified_count > 0:
        return jsonify({'success': True, 'message': f'Registro {action} exitosamente'})
    else:
        return jsonify({'success': False, 'message': 'Error al actualizar registro'})

@admin_bp.route('/registrations')
def all_registrations():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))
    
    status_filter = request.args.get('status', 'all')
    query = {} if status_filter == 'all' else {'status': status_filter}
    
    registrations = list(db.db.registrations.find(query).sort('registration_date', -1))
    
    return render_template('admin_registrations.html', registrations=registrations)

@admin_bp.route('/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_user', None)
    return redirect(url_for('admin.admin_login'))