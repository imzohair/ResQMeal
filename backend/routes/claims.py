from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from supabase import create_client
import os
from datetime import datetime

claims_bp = Blueprint('claims', __name__)

# Initialize Supabase
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

@claims_bp.route('', methods=['POST'])
@jwt_required()
def create_claim():
    try:
        ngo_id = get_jwt_identity()
        data = request.get_json()
        listing_id = data.get('listing_id')
        
        if not listing_id:
            return jsonify({'error': 'Listing ID required'}), 400
        
        # Get listing and check if it's available
        listing_response = supabase.table('listings').select('*').eq('id', listing_id).single().execute()
        
        if listing_response.data is None:
            return jsonify({'error': 'Listing not found'}), 404
        
        listing = listing_response.data
        
        if listing['status'] != 'available':
            return jsonify({'error': 'Listing is no longer available'}), 400
        
        # Check if NGO user has correct role
        ngo_response = supabase.table('users').select('*').eq('id', ngo_id).single().execute()
        ngo = ngo_response.data
        
        if ngo['role'] != 'ngo':
            return jsonify({'error': 'Only NGOs can claim listings'}), 403
        
        # Create claim
        claim_data = {
            'listing_id': listing_id,
            'ngo_id': ngo_id,
            'claimed_at': datetime.utcnow().isoformat(),
            'status': 'claimed'
        }
        
        claim_response = supabase.table('claims').insert(claim_data).execute()
        
        if claim_response.data is None:
            return jsonify({'error': 'Failed to create claim'}), 500
        
        # Update listing status to claimed
        supabase.table('listings').update({'status': 'claimed'}).eq('id', listing_id).execute()
        
        return jsonify({'claim': claim_response.data[0]}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@claims_bp.route('/<int:claim_id>', methods=['PATCH'])
@jwt_required()
def update_claim(claim_id):
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['claimed', 'picked_up', 'completed']:
            return jsonify({'error': 'Invalid status'}), 400
        
        # Get current claim
        current_response = supabase.table('claims').select('*').eq('id', claim_id).single().execute()
        
        if current_response.data is None:
            return jsonify({'error': 'Claim not found'}), 404
        
        claim = current_response.data
        
        # Check if user owns the claim (NGO)
        if claim['ngo_id'] != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Update claim status
        update_data = {'status': new_status}
        
        if new_status == 'picked_up':
            update_data['picked_up_at'] = datetime.utcnow().isoformat()
        elif new_status == 'completed':
            update_data['completed_at'] = datetime.utcnow().isoformat()
            # Update listing status to completed
            supabase.table('listings').update({'status': 'completed'}).eq('id', claim['listing_id']).execute()
        
        update_response = supabase.table('claims').update(update_data).eq('id', claim_id).execute()
        
        if update_response.data is None:
            return jsonify({'error': 'Failed to update claim'}), 500
        
        return jsonify({'claim': update_response.data[0]}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@claims_bp.route('/ngo/<int:ngo_id>', methods=['GET'])
@jwt_required()
def get_ngo_claims(ngo_id):
    try:
        user_id = get_jwt_identity()
        
        # Check if user is requesting their own claims
        if user_id != ngo_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        response = supabase.table('claims').select('*').eq('ngo_id', ngo_id).execute()
        
        if response.data is None:
            return jsonify({'claims': []}), 200
        
        return jsonify({'claims': response.data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@claims_bp.route('/donor/<int:donor_id>', methods=['GET'])
@jwt_required()
def get_donor_claims(donor_id):
    try:
        user_id = get_jwt_identity()
        
        # Check if user is requesting their own claims
        if user_id != donor_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get all claims for donor's listings
        response = supabase.table('claims').select('*, listings!inner(*)').eq('listings.donor_id', donor_id).execute()
        
        if response.data is None:
            return jsonify({'claims': []}), 200
        
        return jsonify({'claims': response.data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
