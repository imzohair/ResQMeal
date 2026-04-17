# ResQMeal — AI-Powered Food Rescue Platform

A production-ready single-page application that connects food donors with NGOs to reduce food waste and fight hunger using AI-powered matching and real-time notifications.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.9+
- Supabase account
- OpenAI API key

### Frontend Setup
```bash
cd frontend
npm install
cp .env.example .env
# Edit .env with your Supabase credentials
npm run dev
```

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python app.py
```

### Database Setup
1. Create a new Supabase project
2. Run the SQL schema from `database/schema.sql`
3. Configure authentication settings
4. Set up real-time subscriptions

## 🏗️ Tech Stack

### Frontend
- **React 19** with Vite
- **Tailwind CSS** for styling
- **Framer Motion** for animations
- **React Router** for navigation
- **Recharts** for data visualization
- **Supabase** for real-time data

### Backend
- **Flask** REST API
- **Supabase** PostgreSQL database
- **OpenAI GPT-4** for AI insights
- **APScheduler** for background jobs
- **JWT** authentication

## 📊 Features

### 🎯 Core Functionality
- **Smart Matching**: AI-powered food-to-NGO matching based on location, quantity, and urgency
- **Real-time Updates**: Live notifications for new listings and status changes
- **Risk Scoring**: Automatic waste risk calculation for each food listing
- **Gamification**: ResQ Score system to incentivize donors

### 📱 User Roles
- **Donors**: Post surplus food, track impact, get AI recommendations
- **NGOs**: Browse available food, claim listings, manage pickups

### 🤖 AI Features
- **Expired Food Analysis**: Automatic analysis of why food wasn't claimed
- **Smart Suggestions**: AI-powered posting advice for donors
- **Pre-matching**: Predictive NGO matching

### 📈 Dashboards
- **Landing Page**: Live activity feed, impact metrics
- **Donor Dashboard**: ResQ Score, active listings, AI insights
- **NGO Dashboard**: Map view, claiming system, route planning
- **Impact Dashboard**: Analytics, charts, real-time metrics
- **Insights Page**: Demand heatmaps, expired food analysis

## 🗄️ Database Schema

### Tables
- `users`: User profiles with roles (donor/ngo) and ResQ scores
- `listings`: Food listings with expiry times and risk scores
- `claims`: Claim records with status tracking
- `ai_insights`: AI-generated analysis and recommendations
- `notifications`: Real-time notification system

## 🔧 Configuration

### Environment Variables

#### Frontend (.env)
```
VITE_SUPABASE_URL=your_supabase_project_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
VITE_API_BASE_URL=http://localhost:5000/api
VITE_GOOGLE_MAPS_API_KEY=your_google_maps_api_key
```

#### Backend (.env)
```
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_service_key
OPENAI_API_KEY=your_openai_api_key
JWT_SECRET=your_jwt_secret_key
FLASK_ENV=development
```

## 🚀 Deployment

### Frontend (Vercel/Netlify)
1. Build: `npm run build`
2. Deploy dist/ folder
3. Set environment variables

### Backend (Heroku/Render)
1. Deploy Flask app
2. Configure environment variables
3. Set up background worker for expiry checking

### Database (Supabase)
1. Deploy schema to production
2. Configure Row Level Security
3. Set up real-time subscriptions

## 🔄 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Current user info

### Listings
- `POST /api/listings` - Create food listing
- `GET /api/listings` - Get available listings
- `PATCH /api/listings/:id/status` - Update listing status

### Claims
- `POST /api/claims` - Create claim
- `PATCH /api/claims/:id` - Update claim status

### AI
- `POST /api/ai/analyze-expired` - Analyze expired food
- `GET /api/ai/smart-suggestions` - Get posting advice
- `GET /api/ai/pre-match` - Get NGO matches

## 🎨 Design System

### Colors
- Primary: Emerald (#10b981)
- Accent: Teal (#14b8a6)
- Warning: Amber (#f59e0b)
- Danger: Red (#ef4444)

### Components
- Glass morphism cards with backdrop blur
- Gradient buttons with hover effects
- Animated counters and transitions
- Responsive grid layouts

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For support, please create an issue in the repository or contact the development team.

---

**Built with ❤️ to reduce food waste and fight hunger**
