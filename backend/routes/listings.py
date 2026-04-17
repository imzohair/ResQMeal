from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from supabase import create_client
import os
from datetime import datetime, timedelta
from utils.score_calculator import calculate_waste_risk_score

listings_bp = Blueprint('listings', __name__)

# Initialize Supabase
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

@listings_bp.route('', methods=['POST'])
@jwt_required()
def create_listing():
    try:
        donor_id = get_jwt_identity()
        data = request.get_json()
        
        food_name = data.get('food_name')
        quantity_meals = data.get('quantity_meals')
        cooked_at = data.get('cooked_at')
        location_lat = data.get('location_lat')
        location_lng = data.get('location_lng')
        location_address = data.get('location_address')
        
        if not all([food_name, quantity_meals, cooked_at, location_lat, location_lng, location_address]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Parse cooked_at timestamp
        if isinstance(cooked_at, str):
            cooked_at = datetime.fromisoformat(cooked_at.replace('Z', '+00:00'))
        
        # Set expires_at to cooked_at + 10 hours
        expires_at = cooked_at + timedelta(hours=10)
        
        # Calculate initial waste risk score
        waste_risk_score = calculate_waste_risk_score(
            location_lat, location_lng, 
            quantity_meals, 
            expires_at
        )
        
        listing_data = {
            'donor_id': donor_id,
            'food_name': food_name,
            'quantity_meals': quantity_meals,
            'cooked_at': cooked_at.isoformat(),
            'expires_at': expires_at.isoformat(),
            'location_lat': location_lat,
            'location_lng': location_lng,
            'location_address': location_address,
            'status': 'available',
            'waste_risk_score': waste_risk_score,
            'created_at': datetime.utcnow().isoformat()
        }
        
        response = supabase.table('listings').insert(listing_data).execute()
        
        if response.data is None:
            return jsonify({'error': 'Failed to create listing'}), 500
        
        return jsonify({'listing': response.data[0]}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@listings_bp.route('', methods=['GET'])
def get_listings():
    try:
        # Get query parameters
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        
        # Get active listings
        response = supabase.table('listings').select('*').eq('status', 'available').execute()
        
        if response.data is None:
            return jsonify({'listings': []}), 200
        
        listings = response.data
        
        # If lat/lng provided, sort by distance and other factors
        if lat and lng:
            for listing in listings:
                # Calculate distance (simple haversine formula)
                distance = calculate_distance(lat, lng, listing['location_lat'], listing['location_lng'])
                listing['distance_km'] = distance
                
                # Calculate expiry urgency
                expires_at = datetime.fromisoformat(listing['expires_at'].replace('Z', '+00:00'))
                time_remaining = (expires_at - datetime.utcnow()).total_seconds() / 3600  # hours
                expiry_urgency = max(0, 1 - (time_remaining / 10))
                
                # Calculate quantity score
                quantity_score = min(listing['quantity_meals'] / 200, 1)
                
                # Calculate final sort score
                listing['sort_score'] = (distance * 0.4) + (expiry_urgency * 0.4) + (quantity_score * 0.2)
            
            # Sort by sort_score (lower is better)
            listings.sort(key=lambda x: x['sort_score'])
        
        return jsonify({'listings': listings}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@listings_bp.route('/<int:listing_id>', methods=['GET'])
def get_listing(listing_id):
    try:
        response = supabase.table('listings').select('*').eq('id', listing_id).single().execute()
        
        if response.data is None:
            return jsonify({'error': 'Listing not found'}), 404
        
        return jsonify({'listing': response.data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@listings_bp.route('/<int:listing_id>/status', methods=['PATCH'])
@jwt_required()
def update_listing_status(listing_id):
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['available', 'claimed', 'picked_up', 'completed', 'expired']:
            return jsonify({'error': 'Invalid status'}), 400
        
        # Get current listing
        current_response = supabase.table('listings').select('*').eq('id', listing_id).single().execute()
        
        if current_response.data is None:
            return jsonify({'error': 'Listing not found'}), 404
        
        listing = current_response.data
        
        # Check if user owns the listing
        if listing['donor_id'] != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Update status
        update_response = supabase.table('listings').update({'status': new_status}).eq('id', listing_id).execute()
        
        if update_response.data is None:
            return jsonify({'error': 'Failed to update status'}), 500
        
        # Update ResQ score if status changed to completed or expired
        if new_status == 'completed':
            supabase.table('users').update({'resq_score': 'resq_score + 10'}).eq('id', user_id).execute()
        elif new_status == 'expired':
            supabase.table('users').update({'resq_score': 'resq_score - 5'}).eq('id', user_id).execute()
        
        return jsonify({'listing': update_response.data[0]}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@listings_bp.route('/<int:listing_id>', methods=['DELETE'])
@jwt_required()
def delete_listing(listing_id):
    try:
        user_id = get_jwt_identity()
        
        # Get current listing
        current_response = supabase.table('listings').select('*').eq('id', listing_id).single().execute()
        
        if current_response.data is None:
            return jsonify({'error': 'Listing not found'}), 404
        
        listing = current_response.data
        
        # Check if user owns the listing and it's still available
        if listing['donor_id'] != user_id or listing['status'] != 'available':
            return jsonify({'error': 'Cannot delete listing'}), 403
        
        # Delete listing
        supabase.table('listings').delete().eq('id', listing_id).execute()
        
        return jsonify({'message': 'Listing deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate distance between two points in kilometers using Haversine formula"""
    from math import radians, cos, sin, asin, sqrt
    
    # Convert decimal degrees to radians
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlng/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Radius of earth in kilometers
    
    return c * r
