from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from supabase import create_client
import os
import json
from datetime import datetime
from utils.openai_client import get_openai_client

ai_bp = Blueprint('ai', __name__)

# Initialize Supabase
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

@ai_bp.route('/analyze-expired', methods=['POST'])
@jwt_required()
def analyze_expired_food():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        listing_id = data.get('listing_id')
        
        if not listing_id:
            return jsonify({'error': 'Listing ID required'}), 400
        
        # Get listing details
        listing_response = supabase.table('listings').select('*').eq('id', listing_id).single().execute()
        
        if listing_response.data is None:
            return jsonify({'error': 'Listing not found'}), 404
        
        listing = listing_response.data
        
        # Check if user owns the listing
        if listing['donor_id'] != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Check if listing is expired
        if listing['status'] != 'expired':
            return jsonify({'error': 'Listing is not expired'}), 400
        
        # Get nearby NGOs count (simplified)
        ngos_response = supabase.table('users').select('*').eq('role', 'ngo').execute()
        ngos_count = len(ngos_response.data) if ngos_response.data else 0
        
        # Prepare OpenAI prompt
        system_prompt = """You are a food waste analyst for a redistribution platform. Analyze why a food listing was not claimed and provide 2-3 actionable recommendations for the donor. Be concise, practical, and encouraging. Respond in JSON format: { "reason": "string", "recommendations": ["string1", "string2"] }"""
        
        user_prompt = f"""Food: {listing['food_name']}, Quantity: {listing['quantity_meals']} meals, Posted at: {listing['created_at']}, Expired at: {listing['expires_at']}, Number of NGOs in area: {ngos_count}"""
        
        # Call OpenAI
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        
        ai_response = json.loads(response.choices[0].message.content)
        
        # Store analysis in ai_insights table
        insight_data = {
            'listing_id': listing_id,
            'insight_type': 'expired_analysis',
            'content': json.dumps(ai_response),
            'created_at': datetime.utcnow().isoformat()
        }
        
        supabase.table('ai_insights').insert(insight_data).execute()
        
        return jsonify({'analysis': ai_response}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/smart-suggestions', methods=['GET'])
def get_smart_suggestions():
    try:
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        quantity = request.args.get('quantity', type=int, default=1)
        
        if not lat or not lng:
            return jsonify({'error': 'Location coordinates required'}), 400
        
        # Get nearby NGOs count (simplified)
        ngos_response = supabase.table('users').select('*').eq('role', 'ngo').execute()
        ngos_count = len(ngos_response.data) if ngos_response.data else 0
        
        # Prepare OpenAI prompt
        system_prompt = """You are a smart advisor for food donors on a rescue platform. Based on location data and quantity, give 3 short, actionable suggestions. Respond in JSON format: { "suggestions": [ { "icon": "emoji", "title": "short title", "body": "detailed suggestion" } ] }"""
        
        user_prompt = f"""Donor location coordinates: ({lat}, {lng}), Quantity planning to post: {quantity} meals, Current time: {datetime.now().strftime('%H:%M')}, Day of week: {datetime.now().strftime('%A')}, NGOs within 5km: {ngos_count}"""
        
        # Call OpenAI
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        
        ai_response = json.loads(response.choices[0].message.content)
        
        return jsonify({'suggestions': ai_response['suggestions']}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/pre-match', methods=['GET'])
def get_pre_match():
    try:
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        quantity = request.args.get('quantity', type=int, default=1)
        
        if not lat or not lng:
            return jsonify({'error': 'Location coordinates required'}), 400
        
        # Get nearby NGOs (simplified - in real implementation would calculate actual distance)
        ngos_response = supabase.table('users').select('*').eq('role', 'ngo').limit(3).execute()
        
        if ngos_response.data is None:
            return jsonify({'ngos': []}), 200
        
        ngos = ngos_response.data
        
        # Add distance calculation (simplified)
        for ngo in ngos:
            ngo['distance_km'] = 5.0  # Placeholder distance
        
        return jsonify({'ngos': ngos}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
