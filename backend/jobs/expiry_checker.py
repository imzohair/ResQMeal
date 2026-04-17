from supabase import create_client
import os
from datetime import datetime
from utils.openai_client import get_openai_client
import json

def check_expired_listings():
    """Background job to check for expired listings and mark them as expired"""
    try:
        # Initialize Supabase
        supabase = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))
        
        # Get listings that have expired but are still marked as available
        current_time = datetime.utcnow().isoformat()
        response = supabase.table('listings').select('*').eq('status', 'available').lt('expires_at', current_time).execute()
        
        if response.data is None:
            return
        
        expired_listings = response.data
        
        for listing in expired_listings:
            # Mark listing as expired
            supabase.table('listings').update({'status': 'expired'}).eq('id', listing['id']).execute()
            
            # Update donor's ResQ score (subtract 5 points)
            supabase.table('users').update({'resq_score': 'resq_score - 5'}).eq('id', listing['donor_id']).execute()
            
            # Create notification for donor
            notification_data = {
                'user_id': listing['donor_id'],
                'message': f"Your listing '{listing['food_name']}' has expired without being claimed.",
                'type': 'expired',
                'read': False,
                'created_at': datetime.utcnow().isoformat()
            }
            supabase.table('notifications').insert(notification_data).execute()
            
            # Trigger AI analysis (async - don't block the job)
            try:
                # Get nearby NGOs count
                ngos_response = supabase.table('users').select('*').eq('role', 'ngo').execute()
                ngos_count = len(ngos_response.data) if ngos_response.data else 0
                
                # Prepare OpenAI prompt
                system_prompt = """You are a food waste analyst for a redistribution platform. Analyze why a food listing was not claimed and provide 2-3 actionable recommendations for the donor. Be concise, practical, and encouraging. Respond in JSON format: { "reason": "string", "recommendations": ["string1", "string2"] }"""
                
                user_prompt = f"""Food: {listing['food_name']}, Quantity: {listing['quantity_meals']} meals, Posted at: {listing['created_at']}, Expired at: {listing['expires_at']}, Number of NGOs in area: {ngos_count}"""
                
                # Call OpenAI
                client = get_openai_client()
                ai_response = client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.7
                )
                
                analysis = json.loads(ai_response.choices[0].message.content)
                
                # Store analysis in ai_insights table
                insight_data = {
                    'listing_id': listing['id'],
                    'insight_type': 'expired_analysis',
                    'content': json.dumps(analysis),
                    'created_at': datetime.utcnow().isoformat()
                }
                supabase.table('ai_insights').insert(insight_data).execute()
                
            except Exception as e:
                print(f"Failed to generate AI analysis for listing {listing['id']}: {e}")
                # Continue with other listings even if AI analysis fails
        
        print(f"Processed {len(expired_listings)} expired listings")
        
    except Exception as e:
        print(f"Error in expiry checker job: {e}")
