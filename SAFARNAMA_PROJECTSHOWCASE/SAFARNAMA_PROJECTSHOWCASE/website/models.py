from bson import ObjectId # type: ignore
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import re
from datetime import datetime


class User:
    def __init__(self, name, email, password_hash=None, created_at=None):
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at or datetime.now()
    
    def set_password(self, password):
        """Hash and set the user's password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if the provided password matches the user's password"""
        return check_password_hash(self.password_hash, password)
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password(password):
        """Validate password strength"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        if not re.search(r'[A-Za-z]', password):
            return False, "Password must contain at least one letter"
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        return True, "Password is valid"
    
    def to_dict(self):
        return {
            'name': self.name,
            'email': self.email,
            'password_hash': self.password_hash,
            'created_at': self.created_at
        }
    
    @staticmethod
    def from_dict(data):
        user = User(
            name=data.get('name'),
            email=data.get('email'),
            password_hash=data.get('password_hash'),
            created_at=data.get('created_at')
        )
        return user

class ChatMessage:
    def __init__(self, user_id, message, response, timestamp=None):
        self.user_id = ObjectId(user_id) if isinstance(user_id, str) else user_id
        self.message = message
        self.response = response
        self.timestamp = timestamp or datetime.now()
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'message': self.message,
            'response': self.response,
            'timestamp': self.timestamp
        }
    
    @staticmethod
    def from_dict(data):
        chat = ChatMessage(
            user_id=data.get('user_id'),
            message=data.get('message'),
            response=data.get('response'),
            timestamp=data.get('timestamp')
        )
        return chat

class Place:
    def __init__(self, title, description, image_url, slug, location=None, category=None, 
                 best_time_to_visit=None, entry_fee=None, opening_hours=None):
        self.title = title
        self.description = description
        self.image_url = image_url
        self.slug = slug
        self.location = location or {}
        self.category = category
        self.best_time_to_visit = best_time_to_visit
        self.entry_fee = entry_fee
        self.opening_hours = opening_hours
    
    def to_dict(self):
        return {
            'title': self.title,
            'description': self.description,
            'image_url': self.image_url,
            'slug': self.slug,
            'location': self.location,
            'category': self.category,
            'best_time_to_visit': self.best_time_to_visit,
            'entry_fee': self.entry_fee,
            'opening_hours': self.opening_hours,
        }
    
    @staticmethod
    def from_dict(data):
        place = Place(
            title=data.get('title'),
            description=data.get('description'),
            image_url=data.get('image_url'),
            slug=data.get('slug'),
            location=data.get('location'),
            category=data.get('category'),
            best_time_to_visit=data.get('best_time_to_visit'),
            entry_fee=data.get('entry_fee'),
            opening_hours=data.get('opening_hours')
        )
        return place