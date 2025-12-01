-- Phase 1: Additional Indexes for Performance Optimization
-- Created: 2025-01-XX
-- Description: Create additional indexes for query optimization

-- Composite indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_invoices_status_date ON invoices(status, date DESC);
CREATE INDEX IF NOT EXISTS idx_invoices_status_confidence ON invoices(status, confidence_score DESC);
CREATE INDEX IF NOT EXISTS idx_invoices_created_at_status ON invoices(created_at DESC, status);

-- Full-text search index on OCR text (if needed)
-- CREATE INDEX IF NOT EXISTS idx_invoices_ocr_text_fts ON invoices USING GIN(to_tsvector('vietnamese', ocr_text));

-- Index on JSONB fields for common queries
CREATE INDEX IF NOT EXISTS idx_invoices_extracted_seller_tax_id ON invoices((extracted_data->>'seller'->>'tax_id'));
CREATE INDEX IF NOT EXISTS idx_invoices_extracted_buyer_tax_id ON invoices((extracted_data->>'buyer'->>'tax_id'));
CREATE INDEX IF NOT EXISTS idx_invoices_extracted_invoice_number ON invoices((extracted_data->>'invoice_number'));

-- Index for processing logs queries
CREATE INDEX IF NOT EXISTS idx_processing_logs_invoice_stage ON processing_logs(invoice_id, stage, created_at DESC);

-- Index for user queries
CREATE INDEX IF NOT EXISTS idx_users_active_role ON users(is_active, role);

