-- ResQMeal Database Schema for Supabase

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('donor', 'ngo')),
    name VARCHAR(255) NOT NULL,
    location_lat DECIMAL(10, 8),
    location_lng DECIMAL(11, 8),
    resq_score INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Listings table
CREATE TABLE IF NOT EXISTS listings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    donor_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    food_name VARCHAR(255) NOT NULL,
    quantity_meals INTEGER NOT NULL CHECK (quantity_meals > 0),
    cooked_at TIMESTAMP WITH TIME ZONE NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    location_lat DECIMAL(10, 8) NOT NULL,
    location_lng DECIMAL(11, 8) NOT NULL,
    location_address TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'claimed', 'picked_up', 'completed', 'expired')),
    waste_risk_score INTEGER DEFAULT 0 CHECK (waste_risk_score >= 0 AND waste_risk_score <= 100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Claims table
CREATE TABLE IF NOT EXISTS claims (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    listing_id UUID NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    ngo_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    claimed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    picked_up_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(20) NOT NULL DEFAULT 'claimed' CHECK (status IN ('claimed', 'picked_up', 'completed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- AI Insights table
CREATE TABLE IF NOT EXISTS ai_insights (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    listing_id UUID REFERENCES listings(id) ON DELETE CASCADE,
    insight_type VARCHAR(50) NOT NULL CHECK (insight_type IN ('expired_analysis', 'recommendation')),
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    message TEXT NOT NULL,
    type VARCHAR(50) NOT NULL CHECK (type IN ('new_listing', 'claimed', 'completed', 'expiring_soon', 'expired')),
    read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_listings_donor_id ON listings(donor_id);
CREATE INDEX IF NOT EXISTS idx_listings_status ON listings(status);
CREATE INDEX IF NOT EXISTS idx_listings_expires_at ON listings(expires_at);
CREATE INDEX IF NOT EXISTS idx_listings_location ON listings(location_lat, location_lng);
CREATE INDEX IF NOT EXISTS idx_claims_listing_id ON claims(listing_id);
CREATE INDEX IF NOT EXISTS idx_claims_ngo_id ON claims(ngo_id);
CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(status);
CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_read ON notifications(read);
CREATE INDEX IF NOT EXISTS idx_ai_insights_listing_id ON ai_insights(listing_id);

-- Function to automatically update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_listings_updated_at BEFORE UPDATE ON listings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_claims_updated_at BEFORE UPDATE ON claims
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Row Level Security (RLS)
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE listings ENABLE ROW LEVEL SECURITY;
ALTER TABLE claims ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_insights ENABLE ROW LEVEL SECURITY;

-- RLS Policies

-- Users can only see their own profile
CREATE POLICY "Users can view own profile" ON users
    FOR SELECT USING (auth.uid() = id);

-- Users can insert their own profile
CREATE POLICY "Users can insert own profile" ON users
    FOR INSERT WITH CHECK (auth.uid() = id);

-- Users can update their own profile
CREATE POLICY "Users can update own profile" ON users
    FOR UPDATE USING (auth.uid() = id);

-- Everyone can view listings
CREATE POLICY "Everyone can view listings" ON listings
    FOR SELECT USING (true);

-- Users can create listings
CREATE POLICY "Users can create listings" ON listings
    FOR INSERT WITH CHECK (auth.uid() = donor_id);

-- Users can update their own listings
CREATE POLICY "Users can update own listings" ON listings
    FOR UPDATE USING (auth.uid() = donor_id);

-- Users can delete their own listings
CREATE POLICY "Users can delete own listings" ON listings
    FOR DELETE USING (auth.uid() = donor_id);

-- Everyone can view claims
CREATE POLICY "Everyone can view claims" ON claims
    FOR SELECT USING (true);

-- NGOs can create claims
CREATE POLICY "NGOs can create claims" ON claims
    FOR INSERT WITH CHECK (
        auth.uid() = ngo_id AND 
        auth.uid() IN (SELECT id FROM users WHERE role = 'ngo')
    );

-- NGOs can update their own claims
CREATE POLICY "NGOs can update own claims" ON claims
    FOR UPDATE USING (auth.uid() = ngo_id);

-- Users can only view their own notifications
CREATE POLICY "Users can view own notifications" ON notifications
    FOR SELECT USING (auth.uid() = user_id);

-- System can create notifications for users
CREATE POLICY "System can create notifications" ON notifications
    FOR INSERT WITH CHECK (true);

-- Users can update their own notifications (mark as read)
CREATE POLICY "Users can update own notifications" ON notifications
    FOR UPDATE USING (auth.uid() = user_id);

-- Everyone can view AI insights
CREATE POLICY "Everyone can view AI insights" ON ai_insights
    FOR SELECT USING (true);

-- System can create AI insights
CREATE POLICY "System can create AI insights" ON ai_insights
    FOR INSERT WITH CHECK (true);

-- Function to automatically calculate waste risk score
CREATE OR REPLACE FUNCTION calculate_waste_risk_score(
    p_location_lat DECIMAL,
    p_location_lng DECIMAL,
    p_quantity_meals INTEGER,
    p_expires_at TIMESTAMP WITH TIME ZONE
)
RETURNS INTEGER AS $$
DECLARE
    distance_score DECIMAL;
    time_score DECIMAL;
    quantity_score DECIMAL;
    risk_score INTEGER;
    hours_remaining DECIMAL;
BEGIN
    -- Distance score (simplified - would calculate actual distance to nearest NGO)
    distance_score := LEAST(5.0 / 20.0, 1.0) * 30;
    
    -- Time score
    hours_remaining := EXTRACT(EPOCH FROM (p_expires_at - NOW())) / 3600;
    time_score := GREATEST(0, 1 - (hours_remaining / 10)) * 40;
    
    -- Quantity score
    quantity_score := LEAST(p_quantity_meals / 200.0, 1.0) * 30;
    
    -- Total risk score
    risk_score := ROUND(distance_score + time_score + quantity_score);
    
    RETURN GREATEST(0, LEAST(100, risk_score));
END;
$$ LANGUAGE plpgsql;

-- Trigger to automatically calculate waste risk score on insert
CREATE OR REPLACE FUNCTION set_initial_waste_risk_score()
RETURNS TRIGGER AS $$
BEGIN
    NEW.waste_risk_score = calculate_waste_risk_score(
        NEW.location_lat,
        NEW.location_lng,
        NEW.quantity_meals,
        NEW.expires_at
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER set_waste_risk_score_trigger
    BEFORE INSERT ON listings
    FOR EACH ROW EXECUTE FUNCTION set_initial_waste_risk_score();

-- Function to update ResQ score
CREATE OR REPLACE FUNCTION update_resq_score(
    p_user_id UUID,
    p_score_change INTEGER
)
RETURNS VOID AS $$
BEGIN
    UPDATE users 
    SET resq_score = GREATEST(0, resq_score + p_score_change)
    WHERE id = p_user_id;
END;
$$ LANGUAGE plpgsql;
