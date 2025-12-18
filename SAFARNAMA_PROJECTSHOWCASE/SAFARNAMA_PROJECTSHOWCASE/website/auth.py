from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
from .database import Database
from .models import User
from bson import ObjectId # type: ignore
import re

auth = Blueprint('auth', __name__)
db = Database()
db.connect()

@auth.route('/login')
def login_page():
    return render_template("login.html")

@auth.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        
        if not name or len(name) < 2:
            return jsonify({
                'success': False, 
                'message': 'Name must be at least 2 characters long'
            }), 400
        
        if not User.validate_email(email):
            return jsonify({
                'success': False, 
                'message': 'Please enter a valid email address'
            }), 400
        
        is_valid, password_message = User.validate_password(password)
        if not is_valid:
            return jsonify({
                'success': False, 
                'message': password_message
            }), 400
        
        
        users_collection = db.get_collection('users')
        existing_user = users_collection.find_one({'email': email})
        
        if existing_user:
            return jsonify({
                'success': False, 
                'message': 'An account with this email already exists'
            }), 400
        
        
        new_user = User(name=name, email=email)
        new_user.set_password(password)
        
        #
        result = users_collection.insert_one(new_user.to_dict())
        
        if result.inserted_id:
            
            session['user_id'] = str(result.inserted_id)
            session['user_name'] = name
            session['user_email'] = email
            
            return jsonify({
                'success': True, 
                'message': 'Registration successful!',
                'redirect': '/home'
            }), 201
        else:
            return jsonify({
                'success': False, 
                'message': 'Registration failed. Please try again.'
            }), 500
            
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({
            'success': False, 
            'message': 'An error occurred during registration'
        }), 500

@auth.route('/signin', methods=['POST'])
def signin():
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({
                'success': False, 
                'message': 'Email and password are required'
            }), 400
        
        
        users_collection = db.get_collection('users')
        user_data = users_collection.find_one({'email': email})
        
        if not user_data:
            return jsonify({
                'success': False, 
                'message': 'Invalid email or password'
            }), 401
        
        
        user = User.from_dict(user_data)
        if not user.check_password(password):
            return jsonify({
                'success': False, 
                'message': 'Invalid email or password'
            }), 401
        
        
        session['user_id'] = str(user_data['_id'])
        session['user_name'] = user_data['name']
        session['user_email'] = user_data['email']
        
        return jsonify({
            'success': True, 
            'message': 'Login successful!',
            'redirect': '/home'
        }), 200
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({
            'success': False, 
            'message': 'An error occurred during login'
        }), 500

@auth.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login_page'))

@auth.route('/check-auth')
def check_auth():
    """Check if user is authenticated"""
    if 'user_id' in session:
        return jsonify({
            'authenticated': True,
            'user_name': session.get('user_name'),
            'user_email': session.get('user_email')
        })
    return jsonify({'authenticated': False})