from datetime import datetime

def calculate_waste_risk_score(lat, lng, quantity_meals, expires_at):
    """
    Calculate waste risk score based on distance, time, and quantity
    Score range: 0-100
    """
    # For now, we'll use a simplified calculation
    # In a real implementation, we'd calculate actual distance to nearest NGOs
    
    # Distance score (placeholder - would calculate actual distance to nearest NGO)
    # Assuming average distance of 5km for demo
    distance_km = 5  # This would be calculated based on actual NGO locations
    distance_score = min(distance_km / 20, 1) * 30
    
    # Time score
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
    
    time_remaining_hours = (expires_at - datetime.utcnow()).total_seconds() / 3600
    time_score = max(0, 1 - (time_remaining_hours / 10)) * 40
    
    # Quantity score
    quantity_score = min(quantity_meals / 200, 1) * 30
    
    # Total risk score
    risk_score = distance_score + time_score + quantity_score
    
    # Clamp to 0-100
    return min(100, max(0, risk_score))

def get_risk_level(score):
    """Get risk level based on score"""
    if score <= 30:
        return "low"
    elif score <= 60:
        return "medium"
    else:
        return "high"
