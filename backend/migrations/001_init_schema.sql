-- Phase 1: Database Schema Initialization
-- Created: 2025-01-XX
-- Description: Create initial database schema for AI OCR Invoice Processing System

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Invoices table
CREATE TABLE invoices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    invoice_serial VARCHAR(50),
    invoice_number VARCHAR(50),
    date DATE,
    
    -- Seller information
    seller_name VARCHAR(255),
    seller_tax_id VARCHAR(20),
    seller_address TEXT,
    
    -- Buyer information
    buyer_name VARCHAR(255),
    buyer_tax_id VARCHAR(20),
    buyer_address TEXT,
    
    -- Financial information
    total_amount_pre_tax BIGINT,
    tax_rate DECIMAL(5,2),
    tax_amount BIGINT,
    total_amount BIGINT,
    
    -- Processing information
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'REVIEW_NEEDED', 'APPROVED', 'REJECTED', 'FAILED')),
    confidence_score DECIMAL(3,2),
    
    -- OCR and extraction data
    ocr_text TEXT,
    extracted_data JSONB,
    
    -- File storage
    image_url TEXT,
    image_path TEXT,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID,
    approved_by UUID,
    approved_at TIMESTAMP,
    
    -- Indexes for common queries
    CONSTRAINT invoices_status_check CHECK (status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'REVIEW_NEEDED', 'APPROVED', 'REJECTED', 'FAILED'))
);

-- Line items table
CREATE TABLE invoice_line_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    invoice_id UUID NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    unit VARCHAR(50),
    quantity DECIMAL(10,2),
    unit_price BIGINT,
    amount BIGINT,
    line_number INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    
    CONSTRAINT line_items_invoice_fk FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
);

-- Processing logs table
CREATE TABLE processing_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    invoice_id UUID NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    stage VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('STARTED', 'COMPLETED', 'FAILED', 'RETRY')),
    message TEXT,
    error_details JSONB,
    processing_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    
    CONSTRAINT processing_logs_invoice_fk FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE,
    CONSTRAINT processing_logs_status_check CHECK (status IN ('STARTED', 'COMPLETED', 'FAILED', 'RETRY'))
);

-- Users table (for authentication and authorization)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user' CHECK (role IN ('admin', 'accountant', 'user')),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    CONSTRAINT users_role_check CHECK (role IN ('admin', 'accountant', 'user'))
);

-- Create indexes for performance
CREATE INDEX idx_invoices_status ON invoices(status);
CREATE INDEX idx_invoices_date ON invoices(date);
CREATE INDEX idx_invoices_seller_tax_id ON invoices(seller_tax_id);
CREATE INDEX idx_invoices_buyer_tax_id ON invoices(buyer_tax_id);
CREATE INDEX idx_invoices_created_at ON invoices(created_at);
CREATE INDEX idx_invoices_confidence_score ON invoices(confidence_score);
CREATE INDEX idx_extracted_data ON invoices USING GIN(extracted_data);

CREATE INDEX idx_line_items_invoice_id ON invoice_line_items(invoice_id);
CREATE INDEX idx_line_items_line_number ON invoice_line_items(invoice_id, line_number);

CREATE INDEX idx_processing_logs_invoice_id ON processing_logs(invoice_id);
CREATE INDEX idx_processing_logs_stage ON processing_logs(stage);
CREATE INDEX idx_processing_logs_created_at ON processing_logs(created_at);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_invoices_updated_at BEFORE UPDATE ON invoices
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default admin user (password: admin123 - CHANGE IN PRODUCTION!)
-- Password hash is bcrypt hash of 'admin123'
INSERT INTO users (username, email, password_hash, full_name, role) 
VALUES (
    'admin',
    'admin@aiocr.local',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYq1Q5q5q5q', -- Change this!
    'System Administrator',
    'admin'
) ON CONFLICT (username) DO NOTHING;

