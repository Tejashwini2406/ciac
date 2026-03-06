-- Create extensions (basic PostgreSQL, no timescaledb/postgis for MVP)
-- CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;
-- CREATE EXTENSION IF NOT EXISTS postgis CASCADE;

-- Create raw_readings table for storing ingested data
CREATE TABLE IF NOT EXISTS raw_readings (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source VARCHAR(50) NOT NULL,
    lat DECIMAL(10, 8) NOT NULL,
    lon DECIMAL(11, 8) NOT NULL,
    wind_speed DECIMAL(10, 2),
    gust DECIMAL(10, 2),
    mslp DECIMAL(10, 2),
    wave_hs DECIMAL(10, 2),
    wave_tp DECIMAL(10, 2),
    temperature DECIMAL(10, 2),
    humidity DECIMAL(10, 2),
    precipitation DECIMAL(10, 2),
    raw_data JSONB,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Create features table
CREATE TABLE IF NOT EXISTS features_mumbai (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    lat DECIMAL(10, 8) NOT NULL,
    lon DECIMAL(11, 8) NOT NULL,
    wind_speed DECIMAL(10, 2),
    gust DECIMAL(10, 2),
    mslp DECIMAL(10, 2),
    wave_hs DECIMAL(10, 2),
    wave_tp DECIMAL(10, 2),
    pressure_drop_30m DECIMAL(10, 2),
    gust_ratio DECIMAL(10, 2),
    wave_steepness DECIMAL(10, 2),
    rolling_mean_wind_3h DECIMAL(10, 2),
    rolling_mean_mslp_3h DECIMAL(10, 2),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Create models table
CREATE TABLE IF NOT EXISTS models (
    id SERIAL PRIMARY KEY,
    version VARCHAR(50) UNIQUE NOT NULL,
    model_path VARCHAR(255) NOT NULL,
    model_type VARCHAR(50),
    metrics JSONB,
    training_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    active BOOLEAN DEFAULT FALSE
);

-- Create alerts table
CREATE TABLE IF NOT EXISTS alerts (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    boat_id VARCHAR(100) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    hazard_prob DECIMAL(10, 4),
    location VARCHAR(255),
    message TEXT,
    mqtt_published BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Create boats table
CREATE TABLE IF NOT EXISTS boats (
    id SERIAL PRIMARY KEY,
    boat_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255),
    mmsi VARCHAR(50),
    lat DECIMAL(10, 8),
    lon DECIMAL(11, 8),
    speed_kn DECIMAL(10, 2),
    status VARCHAR(20) DEFAULT 'offline',
    last_location VARCHAR(255),
    last_update TIMESTAMPTZ,
    preferred_comm VARCHAR(20),
    phone_number VARCHAR(20),
    email VARCHAR(255),
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Create acknowledgments table
CREATE TABLE IF NOT EXISTS acks (
    id BIGSERIAL PRIMARY KEY,
    alert_id BIGINT NOT NULL,
    boat_id VARCHAR(100),
    acknowledged_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    ack_type VARCHAR(50),
    notes TEXT
);

-- Create ingestion logs table
CREATE TABLE IF NOT EXISTS ingestion_logs (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source VARCHAR(50),
    status VARCHAR(20),
    records_processed INT,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Seed sample boats
INSERT INTO boats (boat_id, name, mmsi, lat, lon, speed_kn, status, preferred_comm, phone_number) VALUES
    ('demo_boat_1', 'Marico I', '413392156', 19.082, 72.88, 12.5, 'online', 'mqtt', '+91-9876543210'),
    ('demo_boat_2', 'Shyama', '413392157', 19.085, 72.885, 8.2, 'idle', 'mqtt', '+91-9876543211'),
    ('demo_boat_3', 'Sai Yogi', '413392158', 19.078, 72.875, 15.0, 'online', 'both', '+91-9876543212'),
    ('demo_boat_4', 'Sea Bird', '413392159', 19.090, 72.890, 0.0, 'offline', 'mqtt', '+91-9876543213'),
    ('demo_boat_5', 'Navigator', '413392160', 19.075, 72.870, 10.8, 'online', 'mqtt', '+91-9876543214')
ON CONFLICT (boat_id) DO NOTHING;

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_raw_readings_timestamp ON raw_readings (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_raw_readings_source ON raw_readings (source);
CREATE INDEX IF NOT EXISTS idx_features_timestamp ON features_mumbai (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_boats_boat_id ON boats (boat_id);
CREATE INDEX IF NOT EXISTS idx_ingestion_logs_source ON ingestion_logs (source);
CREATE INDEX IF NOT EXISTS idx_alerts_boat_id ON alerts (boat_id, timestamp DESC);

-- Create views for convenience
CREATE OR REPLACE VIEW latest_readings AS
SELECT DISTINCT ON (source)
    id, timestamp, source, lat, lon, wind_speed, gust, mslp, wave_hs, wave_tp, temperature
FROM raw_readings
ORDER BY source, timestamp DESC;

CREATE OR REPLACE VIEW latest_alerts AS
SELECT
    id, timestamp, boat_id, severity, hazard_prob, message, mqtt_published
FROM alerts
ORDER BY timestamp DESC
LIMIT 100;
