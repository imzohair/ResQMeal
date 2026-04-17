from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from supabase import create_client
import os

notifications_bp = Blueprint('notifications', __name__)

# Initialize Supabase
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

@notifications_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_notifications(user_id):
    try:
        current_user_id = get_jwt_identity()
        
        # Check if user is requesting their own notifications
        if current_user_id != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        response = supabase.table('notifications').select('*').eq('user_id', user_id).order('created_at', desc=True).execute()
        
        if response.data is None:
            return jsonify({'notifications': []}), 200
        
        return jsonify({'notifications': response.data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/<int:notification_id>/read', methods=['PATCH'])
@jwt_required()
def mark_notification_read(notification_id):
    try:
        user_id = get_jwt_identity()
        
        # Get notification and check ownership
        notification_response = supabase.table('notifications').select('*').eq('id', notification_id).single().execute()
        
        if notification_response.data is None:
            return jsonify({'error': 'Notification not found'}), 404
        
        notification = notification_response.data
        
        if notification['user_id'] != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Mark as read
        update_response = supabase.table('notifications').update({'read': True}).eq('id', notification_id).execute()
        
        if update_response.data is None:
            return jsonify({'error': 'Failed to update notification'}), 500
        
        return jsonify({'notification': update_response.data[0]}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
