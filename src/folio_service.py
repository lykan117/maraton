# folio_service.py
from pymongo import MongoClient

class FolioService:
    def __init__(self, db):
        self.db = db
        self.counter_collection = db['counters']
        self._initialize_counter()
    
    def _initialize_counter(self):
        """Inicializar el contador si no existe"""
        if not self.counter_collection.find_one({'_id': 'registration_folio'}):
            self.counter_collection.insert_one({
                '_id': 'registration_folio',
                'sequence_value': 1
            })
    
    def get_next_folio(self):
        """Obtener el siguiente folio en formato 0001-9999"""
        result = self.counter_collection.find_one_and_update(
            {'_id': 'registration_folio'},
            {'$inc': {'sequence_value': 1}},
            return_document=True
        )
        
        sequence = result['sequence_value']
        
        # Reiniciar si supera 9999
        if sequence > 9999:
            self.counter_collection.update_one(
                {'_id': 'registration_folio'},
                {'$set': {'sequence_value': 1}}
            )
            sequence = 1
        
        return f"{sequence:04d}"