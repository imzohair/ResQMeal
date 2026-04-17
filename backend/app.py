from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os
from apscheduler.schedulers.background import BackgroundScheduler
from atexit import register

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET', 'your-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False

CORS(app)
jwt = JWTManager(app)

# Import routes
from routes.auth import auth_bp
from routes.listings import listings_bp
from routes.claims import claims_bp
from routes.ai import ai_bp
from routes.impact import impact_bp
from routes.notifications import notifications_bp

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(listings_bp, url_prefix='/api/listings')
app.register_blueprint(claims_bp, url_prefix='/api/claims')
app.register_blueprint(ai_bp, url_prefix='/api/ai')
app.register_blueprint(impact_bp, url_prefix='/api/impact')
app.register_blueprint(notifications_bp, url_prefix='/api/notifications')

# Background job for expiry checking
def start_scheduler():
    from jobs.expiry_checker import check_expired_listings
    
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        func=check_expired_listings,
        trigger="interval",
        minutes=5,
        id='expiry_check_job'
    )
    scheduler.start()
    register(scheduler.shutdown)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'ResQMeal API is running'})

if __name__ == '__main__':
    start_scheduler()
    app.run(debug=True, host='0.0.0.0', port=5000)
