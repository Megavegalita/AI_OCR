# Database Setup Guide

## Overview

Hướng dẫn setup và quản lý PostgreSQL database cho dự án AI OCR.

## Schema Overview

### Tables

1. **invoices** - Lưu thông tin hóa đơn
2. **invoice_line_items** - Lưu chi tiết hàng hóa dịch vụ
3. **processing_logs** - Lưu logs xử lý
4. **users** - Lưu thông tin người dùng

## Quick Start

### 1. Start Database

```bash
docker-compose up -d db
```

### 2. Verify Connection

```bash
docker-compose exec db psql -U postgres -d ai_ocr -c "SELECT version();"
```

### 3. Check Tables

```bash
docker-compose exec db psql -U postgres -d ai_ocr -c "\dt"
```

## Migrations

### Automatic Migration

Migrations tự động chạy khi container start lần đầu từ `backend/migrations/`.

### Manual Migration

```bash
# Run specific migration
docker-compose exec db psql -U postgres -d ai_ocr -f /docker-entrypoint-initdb.d/001_init_schema.sql
docker-compose exec db psql -U postgres -d ai_ocr -f /docker-entrypoint-initdb.d/002_create_indexes.sql
```

## Database Operations

### Connect to Database

```bash
docker-compose exec db psql -U postgres -d ai_ocr
```

### Backup

```bash
docker-compose exec db pg_dump -U postgres ai_ocr > backup_$(date +%Y%m%d).sql
```

### Restore

```bash
docker-compose exec -T db psql -U postgres -d ai_ocr < backup_20250101.sql
```

### Reset Database

```bash
# Drop and recreate
docker-compose exec db psql -U postgres -c "DROP DATABASE IF EXISTS ai_ocr;"
docker-compose exec db psql -U postgres -c "CREATE DATABASE ai_ocr;"
docker-compose restart db
```

## Schema Details

### invoices Table

- **id:** UUID primary key
- **invoice_serial:** Ký hiệu mẫu số
- **invoice_number:** Số hóa đơn
- **date:** Ngày hóa đơn
- **seller_***:** Thông tin người bán
- **buyer_***:** Thông tin người mua
- **total_amount_pre_tax:** Tổng tiền trước thuế
- **tax_amount:** Tiền thuế
- **total_amount:** Tổng thanh toán
- **status:** Trạng thái (PENDING, PROCESSING, COMPLETED, etc.)
- **confidence_score:** Độ tin cậy OCR
- **ocr_text:** Raw OCR text
- **extracted_data:** JSONB với dữ liệu đã extract
- **image_url:** URL ảnh trong MinIO

### invoice_line_items Table

- **id:** UUID primary key
- **invoice_id:** Foreign key to invoices
- **name:** Tên hàng hóa
- **unit:** Đơn vị tính
- **quantity:** Số lượng
- **unit_price:** Đơn giá
- **amount:** Thành tiền
- **line_number:** Số thứ tự dòng

### processing_logs Table

- **id:** UUID primary key
- **invoice_id:** Foreign key to invoices
- **stage:** Giai đoạn xử lý (OCR, EXTRACTION, VALIDATION)
- **status:** Trạng thái (STARTED, COMPLETED, FAILED)
- **message:** Thông báo
- **error_details:** JSONB với chi tiết lỗi
- **processing_time_ms:** Thời gian xử lý (ms)

## Indexes

### Performance Indexes

- `idx_invoices_status` - Filter by status
- `idx_invoices_date` - Filter by date
- `idx_invoices_seller_tax_id` - Search by seller MST
- `idx_invoices_buyer_tax_id` - Search by buyer MST
- `idx_invoices_created_at` - Sort by creation time
- `idx_extracted_data` - GIN index for JSONB queries

### Composite Indexes

- `idx_invoices_status_date` - Common query pattern
- `idx_invoices_status_confidence` - Filter và sort
- `idx_invoices_created_at_status` - Recent invoices by status

## Connection Configuration

### From Application

```python
DATABASE_URL=postgresql://postgres:postgres@db:5432/ai_ocr
```

### Connection Pool Settings

- **Min connections:** 5
- **Max connections:** 20
- **Connection timeout:** 30s

## Troubleshooting

### Connection Refused

```bash
# Check service is running
docker-compose ps db

# Check port
docker-compose port db 5432
```

### Migration Errors

```bash
# Check migration files
ls -la backend/migrations/

# Run migrations manually
docker-compose exec db psql -U postgres -d ai_ocr -f /docker-entrypoint-initdb.d/001_init_schema.sql
```

### Performance Issues

```bash
# Check active connections
docker-compose exec db psql -U postgres -d ai_ocr -c "SELECT count(*) FROM pg_stat_activity;"

# Check slow queries
docker-compose exec db psql -U postgres -d ai_ocr -c "SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"
```

## References

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [asyncpg Documentation](https://magicstack.github.io/asyncpg/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

