from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from supabase import create_client
import os
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

# Initialize Supabase
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        role = data.get('role')  # 'donor' or 'ngo'
        name = data.get('name')
        location_lat = data.get('location_lat')
        location_lng = data.get('location_lng')
        
        if not all([email, password, role, name]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        if role not in ['donor', 'ngo']:
            return jsonify({'error': 'Invalid role. Must be donor or ngo'}), 400
        
        # Create user in Supabase Auth
        auth_response = supabase.auth.sign_up({
            'email': email,
            'password': password,
            'options': {
                'data': {
                    'role': role,
                    'name': name
                }
            }
        })
        
        if auth_response.user is None:
            return jsonify({'error': 'Registration failed'}), 400
        
        # Create user profile in database
        user_data = {
            'id': auth_response.user.id,
            'email': email,
            'role': role,
            'name': name,
            'location_lat': location_lat,
            'location_lng': location_lng,
            'resq_score': 0,
            'created_at': datetime.utcnow().isoformat()
        }
        
        supabase.table('users').insert(user_data).execute()
        
        access_token = create_access_token(identity=auth_response.user.id)
        
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': auth_response.user.id,
                'email': email,
                'role': role,
                'name': name
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        # Authenticate with Supabase
        auth_response = supabase.auth.sign_in_with_password({
            'email': email,
            'password': password
        })
        
        if auth_response.user is None:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Get user profile
        user_response = supabase.table('users').select('*').eq('id', auth_response.user.id).single().execute()
        
        access_token = create_access_token(identity=auth_response.user.id)
        
        return jsonify({
            'access_token': access_token,
            'user': user_response.data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    try:
        user_id = get_jwt_identity()
        user_response = supabase.table('users').select('*').eq('id', user_id).single().execute()
        
        if user_response.data is None:
            return jsonify({'error': 'User not found'}), 404
            
        return jsonify({'user': user_response.data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
