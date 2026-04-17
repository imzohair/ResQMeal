# ResQMeal Deployment Guide

## 🚀 Quick Deployment

### Frontend (Vercel)
```bash
cd frontend
npm run build
# Deploy dist/ folder to Vercel
# Set environment variables in Vercel dashboard:
# - VITE_SUPABASE_URL
# - VITE_SUPABASE_ANON_KEY  
# - VITE_API_BASE_URL
# - VITE_GOOGLE_MAPS_API_KEY
```

### Backend (Heroku/Render)
```bash
cd backend
pip install -r requirements.txt
# Deploy to Heroku/Render
# Set environment variables:
# - SUPABASE_URL
# - SUPABASE_KEY (service key)
# - OPENAI_API_KEY
# - JWT_SECRET
# - FLASK_ENV=production
```

### Database (Supabase)
1. Go to your Supabase project
2. Run the SQL from `database/schema.sql`
3. Enable Row Level Security
4. Set up real-time subscriptions

## 📋 Environment Variables

### Frontend (.env)
```env
VITE_SUPABASE_URL=https://uvxaotbsmzggclqsjcjq.supabase.co
VITE_SUPABASE_ANON_KEY=sb_publishable_cO23ldyQ5Fx6F80_AfSmAg_Hwtz7uO9
VITE_API_BASE_URL=https://your-backend-url.com/api
VITE_GOOGLE_MAPS_API_KEY=AIzaSyATH_xcycHpblAKrIGRMUw6UWQbLiV0Vro
```

### Backend (.env)
```env
SUPABASE_URL=https://uvxaotbsmzggclqsjcjq.supabase.co
SUPABASE_KEY=your_service_key_here
OPENAI_API_KEY=your_openai_key_here
JWT_SECRET=your_jwt_secret_here
FLASK_ENV=production
```

## 🔧 Production Setup

### 1. Database Setup
- Run `database/schema.sql` in Supabase SQL editor
- Configure RLS policies
- Set up authentication providers

### 2. Backend Deployment
- Deploy Flask app to Heroku/Render
- Configure environment variables
- Set up background worker for expiry checking

### 3. Frontend Deployment
- Build and deploy to Vercel/Netlify
- Configure environment variables
- Set up custom domain if needed

### 4. API Configuration
- Update CORS origins for production domain
- Configure webhook endpoints for real-time updates
- Set up monitoring and logging

## 🌐 Domain Configuration

### Frontend
- Point `www.resqmeal.com` to Vercel
- Configure SSL certificate
- Set up redirect rules

### Backend API
- Point `api.resqmeal.com` to backend
- Configure API gateway if needed
- Set up rate limiting

## 📊 Monitoring

### Frontend
- Vercel Analytics
- Google Analytics
- Error tracking (Sentry)

### Backend
- Application monitoring
- Database performance
- API usage metrics

## 🔒 Security

- Enable HTTPS everywhere
- Configure CORS properly
- Set up API rate limiting
- Monitor for suspicious activity
- Regular security updates

## 🚦 Health Checks

- Frontend: Check `/` loads correctly
- Backend: Check `/api/health` endpoint
- Database: Verify connection and data
- Real-time: Test notifications and subscriptions

## 📱 Mobile Optimization

- Responsive design testing
- Performance optimization
- PWA configuration
- App store deployment (optional)

## 🔄 CI/CD Pipeline

### GitHub Actions (Optional)
```yaml
# .github/workflows/deploy.yml
name: Deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy Frontend
        run: # Vercel deploy script
      - name: Deploy Backend  
        run: # Heroku deploy script
```

## 📞 Support

For deployment issues:
1. Check environment variables
2. Verify database connection
3. Review deployment logs
4. Test API endpoints
5. Contact support team

---

**🎉 Your ResQMeal platform is now production-ready!**
