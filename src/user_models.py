# user_models.py
from pymongo import MongoClient
from bson import ObjectId
import bcrypt
from datetime import datetime
from folio_service import FolioService
from email_service import EmailService

class UserModel:
    def __init__(self, db):
        self.db = db
    
    def get_user_by_id(self, user_id):
        """Obtener usuario por ID"""
        return self.db.users.find_one({'_id': ObjectId(user_id)})
    
    def create_user(self, email, password):
        """Crear cuenta de usuario"""
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user_data = {
            'email': email,
            'password': hashed_password,
            'created_at': datetime.utcnow(),
            'is_active': True
        }
        
        try:
            result = self.db.users.insert_one(user_data)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception("El email ya está registrado")

class RegistrationModel:
    def __init__(self, db):
        self.db = db
        self.folio_service = FolioService(db)
        self.email_service = EmailService()
    
    def create_registration(self, user_id, registration_data, payment_file_path):
        """Crear registro de maratón con folio"""
        folio = self.folio_service.get_next_folio()
        
        registration = {
            'user_id': user_id,
            'folio': folio,
            'nombre': registration_data['nombre'],
            'edad': registration_data['edad'],
            'sexo': registration_data['sexo'],
            'talla': registration_data['talla'],
            'peso': registration_data['peso'],
            'telefono': registration_data.get('telefono', ''),
            'emergencia_contacto': registration_data.get('emergencia_contacto', ''),
            'emergencia_telefono': registration_data.get('emergencia_telefono', ''),
            'categoria': registration_data.get('categoria', ''),
            'payment_file': payment_file_path,
            'registration_date': datetime.utcnow(),
            'status': 'pending',  # pending, approved, rejected
            'validated_by': None,
            'validation_date': None,
            'notes': ''
        }
        
        result = self.db.registrations.insert_one(registration)
        registration_id = str(result.inserted_id)
        
        # Enviar email de confirmación
        user = self.db.users.find_one({'_id': ObjectId(user_id)})
        if user:
            self.email_service.send_registration_email(
                user['email'],
                folio,
                registration_data['nombre']
            )
        
        return registration_id, folio