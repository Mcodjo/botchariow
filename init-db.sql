-- ==============================================
-- CHARIOW BOT - Base de données complète
-- ==============================================

-- ==================== OTP & SESSIONS ====================

-- Table des codes OTP
CREATE TABLE IF NOT EXISTS otp_codes (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    code VARCHAR(6) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    attempts INTEGER DEFAULT 0 NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_otp_email ON otp_codes(email);
CREATE INDEX IF NOT EXISTS idx_otp_expires ON otp_codes(expires_at);

-- Table des sessions actives
CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    session_token VARCHAR(500) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL,
    customer_id VARCHAR(255),
    customer_name VARCHAR(255),
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_session_token ON sessions(session_token);
CREATE INDEX IF NOT EXISTS idx_session_email ON sessions(email);
CREATE INDEX IF NOT EXISTS idx_session_expires ON sessions(expires_at);

-- Table pour le rate limiting
CREATE TABLE IF NOT EXISTS rate_limits (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    action_type VARCHAR(50) NOT NULL DEFAULT 'otp_send',
    attempt_count INTEGER DEFAULT 1,
    first_attempt_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_attempt_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(email, action_type)
);

CREATE INDEX IF NOT EXISTS idx_rate_limit_email ON rate_limits(email, action_type);

-- ==================== CONVERSATIONS ====================

-- Table des conversations
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL,
    customer_name VARCHAR(255),
    customer_id VARCHAR(255),
    status VARCHAR(50) DEFAULT 'active',
    is_authenticated BOOLEAN DEFAULT FALSE,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_message_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    total_messages INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_conv_id ON conversations(conversation_id);
CREATE INDEX IF NOT EXISTS idx_conv_email ON conversations(email);
CREATE INDEX IF NOT EXISTS idx_conv_status ON conversations(status);
CREATE INDEX IF NOT EXISTS idx_conv_started ON conversations(started_at);

-- Table des messages
CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    tokens_used INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_msg_conv ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_msg_created ON messages(created_at);

-- ==================== TRANSFERTS ====================

-- Table des transferts vers humain
CREATE TABLE IF NOT EXISTS transfers (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255),
    customer_email VARCHAR(255) NOT NULL,
    customer_name VARCHAR(255),
    customer_id VARCHAR(255),
    reason VARCHAR(255) NOT NULL,
    message TEXT,
    urgency VARCHAR(20) DEFAULT 'normal',
    status VARCHAR(50) DEFAULT 'pending',
    assigned_to VARCHAR(255),
    resolved_at TIMESTAMP,
    resolution_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_transfer_status ON transfers(status);
CREATE INDEX IF NOT EXISTS idx_transfer_email ON transfers(customer_email);
CREATE INDEX IF NOT EXISTS idx_transfer_created ON transfers(created_at);

-- ==================== STATISTIQUES ====================

-- Table des statistiques journalières
CREATE TABLE IF NOT EXISTS daily_stats (
    id SERIAL PRIMARY KEY,
    stat_date DATE NOT NULL UNIQUE,
    total_conversations INTEGER DEFAULT 0,
    total_messages INTEGER DEFAULT 0,
    otp_sent INTEGER DEFAULT 0,
    otp_verified INTEGER DEFAULT 0,
    transfers_created INTEGER DEFAULT 0,
    transfers_resolved INTEGER DEFAULT 0,
    unique_customers INTEGER DEFAULT 0,
    avg_response_time_ms INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_stats_date ON daily_stats(stat_date);

-- ==================== CONFIGURATION ====================

-- Table de configuration du bot
CREATE TABLE IF NOT EXISTS bot_config (
    id SERIAL PRIMARY KEY,
    config_key VARCHAR(100) NOT NULL UNIQUE,
    config_value TEXT,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insérer configuration par défaut
INSERT INTO bot_config (config_key, config_value, description) VALUES
    ('shop_name', 'Chariow', 'Nom de la boutique'),
    ('support_email', 'support@chariow.com', 'Email du support'),
    ('auto_transfer_delay', '30', 'Délai avant transfert auto (secondes)'),
    ('working_hours_start', '09:00', 'Heure d''ouverture'),
    ('working_hours_end', '18:00', 'Heure de fermeture'),
    ('language', 'fr', 'Langue par défaut'),
    ('enable_notifications', 'true', 'Activer les notifications'),
    ('enable_sound_alerts', 'true', 'Activer les alertes sonores'),
    ('webhook_url', '', 'URL Webhook externe')
ON CONFLICT (config_key) DO NOTHING;

-- ==================== LOGS ====================

-- Table pour les logs d'interactions
CREATE TABLE IF NOT EXISTS interaction_logs (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255),
    conversation_id VARCHAR(255),
    action_type VARCHAR(50),
    details JSONB,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_logs_email ON interaction_logs(email);
CREATE INDEX IF NOT EXISTS idx_logs_conv ON interaction_logs(conversation_id);
CREATE INDEX IF NOT EXISTS idx_logs_action ON interaction_logs(action_type);
CREATE INDEX IF NOT EXISTS idx_logs_created ON interaction_logs(created_at);

-- ==================== FONCTIONS ====================

-- Fonction pour mettre à jour updated_at automatiquement
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers pour updated_at
DROP TRIGGER IF EXISTS update_otp_codes_updated_at ON otp_codes;
CREATE TRIGGER update_otp_codes_updated_at
    BEFORE UPDATE ON otp_codes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_sessions_updated_at ON sessions;
CREATE TRIGGER update_sessions_updated_at
    BEFORE UPDATE ON sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_conversations_updated_at ON conversations;
CREATE TRIGGER update_conversations_updated_at
    BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_transfers_updated_at ON transfers;
CREATE TRIGGER update_transfers_updated_at
    BEFORE UPDATE ON transfers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_daily_stats_updated_at ON daily_stats;
CREATE TRIGGER update_daily_stats_updated_at
    BEFORE UPDATE ON daily_stats
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Fonction de nettoyage des données expirées
CREATE OR REPLACE FUNCTION cleanup_expired_data()
RETURNS void AS $$
BEGIN
    DELETE FROM otp_codes WHERE expires_at < CURRENT_TIMESTAMP;
    DELETE FROM sessions WHERE expires_at < CURRENT_TIMESTAMP;
    DELETE FROM rate_limits WHERE last_attempt_at < CURRENT_TIMESTAMP - INTERVAL '24 hours';
    -- Archiver les conversations de plus de 30 jours
    UPDATE conversations SET status = 'archived' 
    WHERE status = 'ended' AND ended_at < CURRENT_TIMESTAMP - INTERVAL '30 days';
END;
$$ LANGUAGE plpgsql;

-- Fonction pour incrémenter les stats journalières
CREATE OR REPLACE FUNCTION increment_daily_stat(stat_name TEXT, increment_value INTEGER DEFAULT 1)
RETURNS void AS $$
BEGIN
    INSERT INTO daily_stats (stat_date) 
    VALUES (CURRENT_DATE) 
    ON CONFLICT (stat_date) DO NOTHING;
    
    EXECUTE format('UPDATE daily_stats SET %I = %I + $1 WHERE stat_date = CURRENT_DATE', stat_name, stat_name)
    USING increment_value;
END;
$$ LANGUAGE plpgsql;

-- ==================== VUES ====================

-- Vue pour les statistiques du tableau de bord
CREATE OR REPLACE VIEW dashboard_stats AS
SELECT 
    (SELECT COUNT(*) FROM conversations WHERE status = 'active') as active_conversations,
    (SELECT COUNT(*) FROM transfers WHERE status = 'pending') as pending_transfers,
    (SELECT COUNT(*) FROM transfers WHERE status = 'resolved' AND DATE(resolved_at) = CURRENT_DATE) as resolved_today,
    (SELECT COALESCE(SUM(otp_sent), 0) FROM daily_stats WHERE stat_date = CURRENT_DATE) as otp_sent_today,
    (SELECT COUNT(DISTINCT email) FROM conversations WHERE DATE(started_at) = CURRENT_DATE) as new_customers_today;

-- Message de confirmation
DO $$
BEGIN
    RAISE NOTICE '✅ Base de données Chariow Bot initialisée avec succès !';
END $$;
