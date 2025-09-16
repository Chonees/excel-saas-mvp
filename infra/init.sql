-- Multi-tenant Excel SaaS Database Schema

-- Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tenants table
CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    is_active BOOLEAN DEFAULT true,
    is_admin BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Excel files table
CREATE TABLE excel_files (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    original_name VARCHAR(255) NOT NULL,
    file_size BIGINT,
    storage_path VARCHAR(500),
    status VARCHAR(50) DEFAULT 'pending', -- pending, processing, completed, error
    error_message TEXT,
    sheets_count INTEGER,
    rows_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Extracted data from Excel
CREATE TABLE excel_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID NOT NULL REFERENCES excel_files(id) ON DELETE CASCADE,
    sheet_name VARCHAR(255),
    row_number INTEGER,
    column_name VARCHAR(255),
    cell_value TEXT,
    data_type VARCHAR(50), -- text, number, date, formula
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Structured data (cleaned and normalized)
CREATE TABLE structured_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID NOT NULL REFERENCES excel_files(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    data_category VARCHAR(100), -- invoice, report, financial, inventory, etc.
    extracted_data JSONB,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ML Predictions
CREATE TABLE predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID NOT NULL REFERENCES excel_files(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    model_type VARCHAR(100), -- classification, regression, anomaly_detection
    model_version VARCHAR(50),
    prediction_type VARCHAR(100), -- document_type, cost_estimation, delay_prediction
    prediction_value TEXT,
    confidence_score FLOAT,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Processing jobs
CREATE TABLE processing_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID NOT NULL REFERENCES excel_files(id) ON DELETE CASCADE,
    job_type VARCHAR(100), -- extraction, cleaning, prediction
    status VARCHAR(50) DEFAULT 'queued', -- queued, running, completed, failed
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_users_tenant ON users(tenant_id);
CREATE INDEX idx_excel_files_tenant ON excel_files(tenant_id);
CREATE INDEX idx_excel_files_status ON excel_files(status);
CREATE INDEX idx_excel_files_user ON excel_files(user_id);
CREATE INDEX idx_excel_data_file ON excel_data(file_id);
CREATE INDEX idx_structured_data_tenant ON structured_data(tenant_id);
CREATE INDEX idx_predictions_tenant ON predictions(tenant_id);
CREATE INDEX idx_processing_jobs_file ON processing_jobs(file_id);
CREATE INDEX idx_processing_jobs_status ON processing_jobs(status);

-- Insert default tenant and admin user
INSERT INTO tenants (id, name, domain) 
VALUES ('11111111-1111-1111-1111-111111111111', 'Demo Company', 'demo.localhost');

-- Password is 'admin123' (will be hashed by the application)
INSERT INTO users (id, tenant_id, email, hashed_password, full_name, is_admin) 
VALUES (
    '22222222-2222-2222-2222-222222222222',
    '11111111-1111-1111-1111-111111111111',
    'admin@demo.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY.CRYO8oIJ2uVq', -- bcrypt hash of 'admin123'
    'Admin User',
    true
);
