from pymongo import MongoClient # type: ignore
from dotenv import load_dotenv
import os

load_dotenv()

class Database:
    def __init__(self):
        self.connection_string = os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/')
        self.database_name = os.environ.get('DB_NAME')
        self.client = None
        self.db = None
    
    def connect(self):
        try:
            self.client = MongoClient(self.connection_string)
            self.db = self.client[self.database_name]
            # Test connection
            self.client.admin.command('ping')
            print("Connected to MongoDB successfully!")
            return True
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            return False
    
    def get_collection(self, collection_name):
        if self.db is not None:
            return self.db[collection_name]
        return None
    
    def close_connection(self):
        if self.client:
            self.client.close()


