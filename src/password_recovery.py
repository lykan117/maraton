# password_recovery.py
from pymongo import MongoClient
from bson import ObjectId
import secrets
import bcrypt
from datetime import datetime, timedelta

class PasswordRecovery:
    def __init__(self, db):
        self.db = db
        self.tokens_collection = db['password_tokens']
    
    def create_recovery_token(self, email):
        """Crear token de recuperación"""
        user = self.db.users.find_one({'email': email})
        if not user:
            return None
        
        # Eliminar tokens previos
        self.tokens_collection.delete_many({'email': email})
        
        # Crear nuevo token
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=24)
        
        token_data = {
            'email': email,
            'token': token,
            'expires_at': expires_at,
            'used': False,
            'created_at': datetime.utcnow()
        }
        
        self.tokens_collection.insert_one(token_data)
        return token
    
    def validate_token(self, token):
        """Validar token de recuperación"""
        token_data = self.tokens_collection.find_one({
            'token': token,
            'used': False,
            'expires_at': {'$gt': datetime.utcnow()}
        })
        
        return token_data if token_data else None
    
    def use_token(self, token, new_password):
        """Usar token para cambiar contraseña"""
        token_data = self.validate_token(token)
        if not token_data:
            return False
        
        # Hashear nueva contraseña
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        
        # Actualizar contraseña del usuario
        result = self.db.users.update_one(
            {'email': token_data['email']},
            {'$set': {'password': hashed_password}}
        )
        
        if result.modified_count > 0:
            # Marcar token como usado
            self.tokens_collection.update_one(
                {'token': token},
                {'$set': {'used': True, 'used_at': datetime.utcnow()}}
            )
            return True
        
        return False