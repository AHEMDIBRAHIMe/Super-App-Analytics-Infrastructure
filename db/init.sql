-- init.sql
-- Star Schema Design for Super-App Analytics

CREATE SCHEMA IF NOT EXISTS analytics;

-- 1. Dimensions (الأبعاد)
CREATE TABLE IF NOT EXISTS analytics.dim_users (
    user_id UUID PRIMARY KEY,
    name VARCHAR(255),
    registration_date TIMESTAMP,
    country VARCHAR(100),
    device_type VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS analytics.dim_services (
    service_id SERIAL PRIMARY KEY,
    service_name VARCHAR(100), -- Ride, Food, Pay, Market
    category VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS analytics.dim_time (
    time_id SERIAL PRIMARY KEY,
    event_timestamp TIMESTAMP UNIQUE,
    event_date DATE,
    event_hour INT,
    day_of_week INT,
    is_weekend BOOLEAN
);

-- 2. Fact Table (جدول الحقائق)
CREATE TABLE IF NOT EXISTS analytics.fct_user_events (
    event_id UUID PRIMARY KEY,
    user_id UUID REFERENCES analytics.dim_users(user_id),
    service_id INT REFERENCES analytics.dim_services(service_id),
    time_id INT REFERENCES analytics.dim_time(time_id),
    event_type VARCHAR(100), -- click, order, payment, review
    revenue NUMERIC(10, 2) DEFAULT 0.0,
    session_duration_seconds INT DEFAULT 0
);

-- 3. Initial Data for Dimensions (بيانات أولية)
INSERT INTO analytics.dim_services (service_name, category) VALUES
    ('Ride Hailing', 'Transport'),
    ('Food Delivery', 'Food'),
    ('Super Pay', 'Finance'),
    ('Marketplace', 'E-commerce')
ON CONFLICT DO NOTHING;
