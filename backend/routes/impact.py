from flask import Blueprint, jsonify
from supabase import create_client
import os

impact_bp = Blueprint('impact', __name__)

# Initialize Supabase
supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

@impact_bp.route('', methods=['GET'])
def get_impact_metrics():
    try:
        # Get total completed listings
        completed_response = supabase.table('listings').select('*').eq('status', 'completed').execute()
        completed_listings = completed_response.data if completed_response.data else []
        
        # Calculate metrics
        total_meals_saved = sum(listing['quantity_meals'] for listing in completed_listings)
        total_waste_kg_reduced = total_meals_saved * 0.3  # 0.3kg per meal
        total_listings_completed = len(completed_listings)
        
        # Get unique NGOs served
        claims_response = supabase.table('claims').select('ngo_id').eq('status', 'completed').execute()
        unique_ngos = len(set(claim['ngo_id'] for claim in claims_response.data)) if claims_response.data else 0
        
        return jsonify({
            'total_meals_saved': total_meals_saved,
            'total_waste_kg_reduced': round(total_waste_kg_reduced, 2),
            'total_ngos_served': unique_ngos,
            'total_listings_completed': total_listings_completed
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
