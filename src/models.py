from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.connection_string = os.getenv('MONGODB_URI')
        self.client = MongoClient(self.connection_string)
        self.db = self.client['marathon_db']
        self._create_indexes()
    
    def _create_indexes(self):
        # Crear índices para mejor performance
        self.db.users.create_index('email', unique=True)
        self.db.registrations.create_index('user_id')
        self.db.registrations.create_index('folio', unique=True)